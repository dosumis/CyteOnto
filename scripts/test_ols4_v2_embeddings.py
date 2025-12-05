#!/usr/bin/env python3
"""
Test OLS4 v2 API for LLM embeddings endpoint.
"""

import requests
import json
import urllib.parse

def test_v2_api_patterns():
    """Test different URL patterns for OLS4 v2 API."""

    cl_id = "CL:0000084"  # T cell
    iri = "http://purl.obolibrary.org/obo/CL_0000084"

    patterns = [
        # Pattern 1: Simple CL ID
        f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{cl_id}/llm_embedding",

        # Pattern 2: URL encoded IRI (single)
        f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{urllib.parse.quote(iri, safe='')}/llm_embedding",

        # Pattern 3: Double encoded IRI
        f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{urllib.parse.quote(urllib.parse.quote(iri, safe=''), safe='')}/llm_embedding",

        # Pattern 4: Without llm_embedding suffix
        f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{urllib.parse.quote(iri, safe='')}",

        # Pattern 5: Terms instead of classes
        f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/terms/{urllib.parse.quote(iri, safe='')}/llm_embedding",

        # Pattern 6: Different base
        f"https://service.tib.eu/ts4tib/api/ontologies/cl/classes/{urllib.parse.quote(iri, safe='')}/llm_embedding",
    ]

    print("=" * 80)
    print("Testing OLS4 v2 API Patterns for LLM Embeddings")
    print("=" * 80)
    print()

    for i, url in enumerate(patterns, 1):
        print(f"Pattern {i}:")
        print(f"  URL: {url}")

        try:
            response = requests.get(url, timeout=10)
            print(f"  Status: {response.status_code}")

            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"  ✓ SUCCESS! Got JSON response")
                    print(f"  Keys: {list(data.keys())[:10]}")

                    # Check for embedding data
                    if isinstance(data, dict):
                        if "embedding" in data or "llm_embedding" in data:
                            print(f"  ✓✓ Found embedding data!")
                            embedding_key = "embedding" if "embedding" in data else "llm_embedding"
                            embedding = data[embedding_key]
                            if isinstance(embedding, list):
                                print(f"  Embedding dimension: {len(embedding)}")
                                print(f"  Sample values: {embedding[:5]}")
                            print()
                            print("Full response:")
                            print(json.dumps(data, indent=2))
                            return data
                except json.JSONDecodeError:
                    print(f"  Response is not JSON")
                    print(f"  Content: {response.text[:200]}")
            else:
                print(f"  Error: {response.reason}")
                if response.text:
                    print(f"  Content preview: {response.text[:200]}")

        except requests.exceptions.RequestException as e:
            print(f"  Request failed: {e}")

        print()

    return None

def check_ols4_api_docs():
    """Check the actual OLS4 API structure."""
    print("=" * 80)
    print("Checking OLS4 API Documentation Structure")
    print("=" * 80)
    print()

    # Try to get API root
    urls = [
        "https://www.ebi.ac.uk/ols4/api/v2/",
        "https://www.ebi.ac.uk/ols4/api/",
    ]

    for url in urls:
        print(f"Checking: {url}")
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"  Status: 200 OK")
                if "_links" in data:
                    print(f"  Available links:")
                    for link_name in data["_links"].keys():
                        print(f"    - {link_name}")
        except Exception as e:
            print(f"  Error: {e}")
        print()

def main():
    print("\nTesting for LLM embeddings in OLS4 v2 API...")
    print()

    result = test_v2_api_patterns()

    if result:
        print("\n" + "=" * 80)
        print("SUCCESS - Found LLM embeddings!")
        print("=" * 80)
        return 0
    else:
        print("\n" + "=" * 80)
        print("No LLM embeddings found via tested patterns")
        print("=" * 80)
        print()
        print("Next steps:")
        print("  1. Check OLS4 API documentation: https://www.ebi.ac.uk/ols4/api-docs")
        print("  2. Contact OLS4 maintainers about embedding access")
        print("  3. Generate embeddings from OLS4 metadata (definitions, synonyms)")
        print()

        check_ols4_api_docs()
        return 1

if __name__ == "__main__":
    exit(main())
