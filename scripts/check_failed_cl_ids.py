#!/usr/bin/env python3
"""
Check the status of failed CL IDs in OLS4.

This script investigates why certain CL IDs failed to fetch embeddings
from OLS4, checking if they are obsolete or no longer exist.
"""

import urllib.parse
import requests
import json
from typing import Optional


FAILED_IDS = [
    "CL:0000054",
    "CL:0000055",
    "CL:0000293",
    "CL:0000452",
    "CL:0000627",
]


def check_cl_id_in_ols4(cl_id: str) -> dict:
    """
    Check if a CL ID exists in OLS4 and get its status.

    Args:
        cl_id: Cell Ontology ID (e.g., "CL:0000084")

    Returns:
        Dictionary with status information
    """
    # Method 1: Try the llm_embedding endpoint (what failed)
    obo_id = cl_id.replace(":", "_")
    iri = f"http://purl.obolibrary.org/obo/{obo_id}"
    encoded_iri = urllib.parse.quote(urllib.parse.quote(iri, safe=''), safe='')

    embedding_url = f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{encoded_iri}/llm_embedding"

    result = {
        "cl_id": cl_id,
        "embedding_exists": False,
        "class_exists": False,
        "is_obsolete": None,
        "label": None,
        "error": None
    }

    # Check embedding endpoint
    try:
        response = requests.get(embedding_url, timeout=10)
        if response.status_code == 200:
            result["embedding_exists"] = True
            return result
    except Exception as e:
        result["error"] = f"Embedding request error: {e}"

    # Method 2: Check if class exists at all using the class endpoint
    class_url = f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{encoded_iri}"

    try:
        response = requests.get(class_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            result["class_exists"] = True
            result["label"] = data.get("label", "N/A")
            result["is_obsolete"] = data.get("isObsolete", False)

            # Get additional info
            if "description" in data:
                desc = data["description"]
                if isinstance(desc, list) and len(desc) > 0:
                    result["description"] = desc[0][:100] + "..." if len(desc[0]) > 100 else desc[0]

            # Check for replacement terms
            if result["is_obsolete"]:
                if "obo_xref" in data:
                    result["xrefs"] = data["obo_xref"]
                if "annotation" in data:
                    # Look for replaced_by or consider annotations
                    annotations = data["annotation"]
                    if "replaced_by" in annotations:
                        result["replaced_by"] = annotations["replaced_by"]
                    if "consider" in annotations:
                        result["consider"] = annotations["consider"]
        elif response.status_code == 404:
            result["class_exists"] = False
    except Exception as e:
        result["error"] = f"Class request error: {e}"

    # Method 3: Try using CURIE-based search
    if not result["class_exists"]:
        search_url = f"https://www.ebi.ac.uk/ols4/api/v2/search?q={cl_id}&ontology=cl&exact=true"
        try:
            response = requests.get(search_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("response", {}).get("numFound", 0) > 0:
                    docs = data["response"]["docs"]
                    if docs:
                        doc = docs[0]
                        result["class_exists"] = True
                        result["label"] = doc.get("label", "N/A")
                        result["is_obsolete"] = doc.get("is_obsolete", False)
        except Exception as e:
            if result["error"]:
                result["error"] += f"; Search error: {e}"
            else:
                result["error"] = f"Search error: {e}"

    return result


def main():
    """Check all failed IDs."""
    print("=" * 80)
    print("Investigating Failed CL IDs in OLS4")
    print("=" * 80)
    print()

    results = []

    for cl_id in FAILED_IDS:
        print(f"Checking {cl_id}...")
        result = check_cl_id_in_ols4(cl_id)
        results.append(result)
        print(f"  Embedding exists: {result['embedding_exists']}")
        print(f"  Class exists: {result['class_exists']}")
        if result['class_exists']:
            print(f"  Label: {result['label']}")
            print(f"  Is obsolete: {result['is_obsolete']}")
            if 'description' in result:
                print(f"  Description: {result['description']}")
            if result['is_obsolete']:
                if 'replaced_by' in result:
                    print(f"  Replaced by: {result['replaced_by']}")
                if 'consider' in result:
                    print(f"  Consider: {result['consider']}")
        if result['error']:
            print(f"  Error: {result['error']}")
        print()

    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()

    obsolete_count = sum(1 for r in results if r['is_obsolete'])
    not_found_count = sum(1 for r in results if not r['class_exists'])

    print(f"Total failed IDs: {len(FAILED_IDS)}")
    print(f"Obsolete terms: {obsolete_count}")
    print(f"Not found in OLS4: {not_found_count}")
    print()

    if obsolete_count > 0:
        print("Obsolete terms:")
        for r in results:
            if r['is_obsolete']:
                print(f"  - {r['cl_id']}: {r['label']}")

    if not_found_count > 0:
        print("Terms not found:")
        for r in results:
            if not r['class_exists']:
                print(f"  - {r['cl_id']}")

    print()
    print("=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    print()

    if obsolete_count > 0 or not_found_count > 0:
        print("The failed IDs are either obsolete or not present in the current CL.")
        print("This confirms the version mismatch hypothesis.")
        print()
        print("Next steps:")
        print("  1. Update local cell_to_cell_ontology.csv with latest CL terms")
        print("  2. Remove obsolete terms from the mapping")
        print("  3. Map obsolete terms to their replacements if available")
        print("  4. Re-run the embedding download")
    else:
        print("All terms exist and are current. The embedding fetch failure may be")
        print("due to other reasons (API issues, timing, etc.)")

    # Save results
    with open("failed_cl_ids_investigation.json", "w") as f:
        json.dump(results, f, indent=2)
    print()
    print("✓ Detailed results saved to: failed_cl_ids_investigation.json")


if __name__ == "__main__":
    main()
