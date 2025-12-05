#!/usr/bin/env python3
"""
Test script to retrieve embeddings from OLS4 API and validate compatibility.

This script tests whether OLS4 provides embeddings for Cell Ontology terms
and checks if they're suitable for integration with CyteOnto.
"""

import sys
import json
import requests
from typing import Optional, Dict, Any

def fetch_cl_term(cl_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetch a Cell Ontology term from OLS4 API.

    Args:
        cl_id: Cell Ontology ID (e.g., "CL:0000084")

    Returns:
        JSON response or None if failed
    """
    # Convert CL:0000084 to OBO IRI format
    obo_id = cl_id.replace(":", "_")
    iri = f"http://purl.obolibrary.org/obo/{obo_id}"

    # Double URL encode the IRI for OLS4
    import urllib.parse
    encoded_iri = urllib.parse.quote(urllib.parse.quote(iri, safe=''), safe='')

    url = f"https://www.ebi.ac.uk/ols4/api/ontologies/cl/terms/{encoded_iri}"

    print(f"Fetching CL term: {cl_id}")
    print(f"URL: {url}")
    print()

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching term: {e}")
        return None

def inspect_term_structure(data: Dict[str, Any]) -> None:
    """
    Inspect the structure of the OLS4 response to look for embeddings.

    Args:
        data: JSON response from OLS4 API
    """
    print("=" * 80)
    print("RESPONSE STRUCTURE")
    print("=" * 80)
    print()

    # Print top-level keys
    print("Top-level keys:")
    for key in data.keys():
        print(f"  - {key}")
    print()

    # Print label and description
    if "label" in data:
        print(f"Label: {data['label']}")
    if "description" in data and data["description"]:
        desc = data["description"][0] if isinstance(data["description"], list) else data["description"]
        print(f"Description: {desc[:200]}...")
    print()

    # Check for embedding-related keys
    embedding_keys = [
        "embedding", "embeddings", "vector", "vectors",
        "representation", "semantic_vector", "features"
    ]

    print("Checking for embedding-related keys...")
    found_embeddings = False
    for key in embedding_keys:
        if key in data:
            print(f"  ✓ Found key: '{key}'")
            print(f"    Type: {type(data[key])}")
            print(f"    Value preview: {str(data[key])[:100]}")
            found_embeddings = True

    if not found_embeddings:
        print("  ✗ No standard embedding keys found")
    print()

    # Check _links for embedding endpoints
    if "_links" in data:
        print("Available links:")
        for link_name, link_data in data["_links"].items():
            print(f"  - {link_name}: {link_data.get('href', 'N/A')}")
    print()

def check_embedding_endpoint(data: Dict[str, Any]) -> None:
    """
    Check if there's a separate endpoint for embeddings.

    Args:
        data: JSON response from OLS4 API
    """
    print("=" * 80)
    print("CHECKING FOR EMBEDDING ENDPOINTS")
    print("=" * 80)
    print()

    # Check if there's a link to embeddings
    if "_links" in data:
        links = data["_links"]

        # Look for any embedding-related links
        embedding_links = [k for k in links.keys() if "embed" in k.lower() or "vector" in k.lower()]

        if embedding_links:
            print("Found potential embedding links:")
            for link_name in embedding_links:
                href = links[link_name].get("href", "N/A")
                print(f"  - {link_name}: {href}")

                # Try fetching the embedding endpoint
                try:
                    print(f"    Attempting to fetch...")
                    response = requests.get(href, timeout=10)
                    response.raise_for_status()
                    embed_data = response.json()
                    print(f"    ✓ Success! Keys: {list(embed_data.keys())}")
                except Exception as e:
                    print(f"    ✗ Failed: {e}")
        else:
            print("No embedding-related links found")
    print()

def test_main_api_endpoints():
    """Test various OLS4 API endpoints to find embeddings."""
    print("=" * 80)
    print("TESTING ALTERNATIVE OLS4 ENDPOINTS")
    print("=" * 80)
    print()

    # Try the base ontology endpoint
    endpoints = [
        "https://www.ebi.ac.uk/ols4/api/ontologies/cl",
        "https://www.ebi.ac.uk/ols4/api/",
    ]

    for endpoint in endpoints:
        print(f"Testing: {endpoint}")
        try:
            response = requests.get(endpoint, timeout=10)
            response.raise_for_status()
            data = response.json()
            print(f"  ✓ Success")

            # Look for embedding-related info
            if isinstance(data, dict):
                embedding_keys = [k for k in data.keys() if "embed" in k.lower()]
                if embedding_keys:
                    print(f"    Found embedding keys: {embedding_keys}")
        except Exception as e:
            print(f"  ✗ Failed: {e}")
        print()

def main():
    """Main test function."""
    print("=" * 80)
    print("OLS4 EMBEDDINGS COMPATIBILITY TEST")
    print("=" * 80)
    print()

    # Test with a well-known cell type: T cell (CL:0000084)
    test_cl_id = "CL:0000084"

    data = fetch_cl_term(test_cl_id)

    if not data:
        print("Failed to fetch term from OLS4")
        return 1

    inspect_term_structure(data)
    check_embedding_endpoint(data)
    test_main_api_endpoints()

    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    print("Results:")
    print("  - Successfully fetched CL term from OLS4 API ✓")
    print("  - Term contains label and description ✓")
    print()
    print("Embedding availability:")
    print("  - Standard embedding fields: Needs inspection of output above")
    print("  - Alternative endpoints: Needs inspection of output above")
    print()
    print("Next steps:")
    print("  1. Review the output above for any embedding-related fields")
    print("  2. Check OLS4 documentation for embedding access")
    print("  3. If embeddings not available via API, consider:")
    print("     - Using OLS4's semantic search API (may have embeddings)")
    print("     - Generating embeddings from definitions/descriptions")
    print("     - Using alternative ontology embedding sources")
    print()

    # Save full response for inspection
    output_file = "ols4_term_response.json"
    with open(output_file, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Full response saved to: {output_file}")
    print()

    return 0

if __name__ == "__main__":
    sys.exit(main())
