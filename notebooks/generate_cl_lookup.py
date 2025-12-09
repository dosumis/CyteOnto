#!/usr/bin/env python3
"""
Generate primary label lookup for CL terms from OLS4 API.
For notebook use only - does not modify cyteonto library data.

Fetches ALL CL terms directly from OLS4 (not from local CSV) to ensure
up-to-date coverage when Cell Ontology is updated.
"""

import json
import re
import time
from pathlib import Path
import requests
from tqdm import tqdm


def fetch_all_cl_terms() -> list[dict]:
    """
    Fetch all CL terms from OLS4 API using pagination.
    Returns list of term data where is_defining_ontology is true.
    """
    base_url = "https://www.ebi.ac.uk/ols4/api/ontologies/cl/terms"
    all_terms = []
    page = 0

    print("Fetching all CL terms from OLS4...")

    max_retries = 3
    while True:
        params = {"page": page, "size": 100}  # Smaller page size to avoid timeouts
        retry_count = 0

        while retry_count < max_retries:
            try:
                response = requests.get(base_url, params=params, timeout=45)
                response.raise_for_status()
                data = response.json()
                break  # Success, exit retry loop
            except requests.exceptions.Timeout:
                retry_count += 1
                if retry_count < max_retries:
                    print(f"\nTimeout on page {page + 1}, retry {retry_count}/{max_retries}...")
                    time.sleep(2 * retry_count)  # Exponential backoff
                else:
                    raise  # Re-raise if all retries exhausted
            except requests.exceptions.RequestException as e:
                retry_count += 1
                if retry_count < max_retries:
                    print(f"\nError on page {page + 1}, retry {retry_count}/{max_retries}: {e}")
                    time.sleep(2 * retry_count)
                else:
                    raise

        print(f"Page {page + 1}...", end=" ")

        # Extract terms from embedded response
        terms = data.get("_embedded", {}).get("terms", [])
        if not terms:
            print("No terms in response")
            break

        # Filter for CL terms where is_defining_ontology is true
        cl_terms_count = 0
        for term in terms:
            if term.get("is_defining_ontology", False):
                all_terms.append(term)
                cl_terms_count += 1

        print(f"Found {cl_terms_count} CL terms")

        # Check if there are more pages
        page_info = data.get("page", {})
        total_pages = page_info.get("totalPages", 1)
        if page >= total_pages - 1:
            print(f"\nCompleted {total_pages} pages")
            break

        page += 1
        time.sleep(0.3)  # Rate limiting

    print(f"\nTotal: Found {len(all_terms)} CL terms")
    return all_terms


def build_lookup(terms: list[dict]) -> dict[str, str]:
    """
    Build CL_ID -> primary_label lookup from OLS4 term data.
    Converts short_form (CL_0000084) to obo_id format (CL:0000084).
    """
    lookup = {}

    for term in tqdm(terms, desc="Building lookup"):
        short_form = term.get("short_form", "")
        label = term.get("label")

        if not label or not short_form:
            continue

        # Convert CL_0000084 -> CL:0000084
        obo_id = short_form.replace("_", ":", 1)
        lookup[obo_id] = label

    return lookup


def main():
    """Generate CL primary label lookup from OLS4."""
    print("=" * 80)
    print("CL Primary Label Lookup Generator")
    print("=" * 80)
    print()

    # Fetch all CL terms from OLS4
    terms = fetch_all_cl_terms()

    if not terms:
        print("Error: No terms fetched from OLS4")
        return 1

    # Build lookup dictionary
    lookup = build_lookup(terms)

    # Save to notebooks directory
    output_path = Path(__file__).parent / "cl_primary_labels.json"
    with open(output_path, "w") as f:
        json.dump(lookup, f, indent=2, sort_keys=True)

    print()
    print(f"✓ Saved {len(lookup)} primary labels to {output_path}")
    print()
    print("Example entries:")
    for cl_id, label in list(lookup.items())[:5]:
        print(f"  {cl_id}: {label}")
    print()

    return 0


if __name__ == "__main__":
    exit(main())
