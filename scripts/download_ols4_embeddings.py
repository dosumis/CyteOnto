#!/usr/bin/env python3
"""
Download LLM embeddings for all Cell Ontology terms from OLS4 API.

This script fetches pre-computed LLM embeddings from the OLS4 v2 API
and saves them in CyteOnto's NPZ format for comparison with other methods.
"""

import sys
import json
import time
import urllib.parse
from pathlib import Path
from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd
import requests
from tqdm import tqdm


def load_cl_terms(mapping_csv_path: str) -> tuple[list[str], list[str]]:
    """
    Load Cell Ontology terms from mapping CSV.

    Args:
        mapping_csv_path: Path to cell_to_cell_ontology.csv

    Returns:
        Tuple of (ontology_ids, labels)
    """
    df = pd.read_csv(mapping_csv_path)

    # Get unique ontology IDs with their primary labels
    unique_df = df.groupby("ontology_id")["label"].first().reset_index()

    ontology_ids = unique_df["ontology_id"].tolist()
    labels = unique_df["label"].tolist()

    print(f"Loaded {len(ontology_ids)} unique CL terms from {mapping_csv_path}")
    return ontology_ids, labels


def fetch_ols4_embedding(cl_id: str, retry_count: int = 3) -> Optional[list[float]]:
    """
    Fetch LLM embedding for a single CL term from OLS4 v2 API.

    Args:
        cl_id: Cell Ontology ID (e.g., "CL:0000084")
        retry_count: Number of retries on failure

    Returns:
        List of embedding values or None if failed
    """
    # Convert CL ID to IRI
    obo_id = cl_id.replace(":", "_")
    iri = f"http://purl.obolibrary.org/obo/{obo_id}"

    # Double URL encode (required by OLS4 v2 API)
    encoded_iri = urllib.parse.quote(urllib.parse.quote(iri, safe=''), safe='')

    url = f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{encoded_iri}/llm_embedding"

    for attempt in range(retry_count):
        try:
            response = requests.get(url, timeout=30)

            if response.status_code == 200:
                embedding = response.json()
                if isinstance(embedding, list) and len(embedding) > 0:
                    return embedding
                else:
                    return None

            elif response.status_code == 404:
                # Term not found - this is expected for some terms
                return None

            elif response.status_code == 429:
                # Rate limited - wait and retry
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
                continue

            else:
                # Other error
                return None

        except requests.exceptions.RequestException:
            if attempt < retry_count - 1:
                time.sleep(1)
                continue
            return None

    return None


def download_all_embeddings(
    cl_ids: list[str],
    labels: list[str],
    output_path: Path,
    rate_limit_delay: float = 0.1,
) -> bool:
    """
    Download embeddings for all CL terms and save to NPZ format.

    Args:
        cl_ids: List of CL IDs
        labels: List of corresponding labels (for progress display)
        output_path: Path to save NPZ file
        rate_limit_delay: Delay between requests (seconds)

    Returns:
        True if successful, False otherwise
    """
    print(f"\nDownloading {len(cl_ids)} embeddings from OLS4...")
    print(f"Output: {output_path}")
    print()

    embeddings = []
    valid_ids = []
    failed_ids = []

    # Create progress bar
    pbar = tqdm(zip(cl_ids, labels), total=len(cl_ids), desc="Fetching embeddings")

    for cl_id, label in pbar:
        pbar.set_postfix_str(f"{cl_id}: {label[:30]}")

        embedding = fetch_ols4_embedding(cl_id)

        if embedding:
            embeddings.append(embedding)
            valid_ids.append(cl_id)
        else:
            failed_ids.append(cl_id)

        # Rate limiting
        time.sleep(rate_limit_delay)

    print()
    print(f"Successfully fetched: {len(valid_ids)}/{len(cl_ids)} embeddings")
    print(f"Failed/missing: {len(failed_ids)} terms")

    if len(embeddings) == 0:
        print("Error: No embeddings were fetched!")
        return False

    # Convert to numpy array
    embeddings_array = np.array(embeddings, dtype=np.float32)
    print(f"\nEmbeddings shape: {embeddings_array.shape}")

    # Save in CyteOnto format
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        np.savez_compressed(
            output_path,
            embeddings=embeddings_array,
            ontology_ids=np.array(valid_ids, dtype=object),
            metadata=np.array(
                {
                    "num_embeddings": len(embeddings_array),
                    "embedding_dim": embeddings_array.shape[1],
                    "version": "1.0",
                    "source": "OLS4_v2_API",
                    "model": "OLS4_LLM_embeddings",
                    "timestamp": datetime.now().isoformat(),
                    "failed_ids": failed_ids,
                    "total_terms": len(cl_ids),
                    "success_rate": len(valid_ids) / len(cl_ids),
                },
                dtype=object,
            ),
        )

        print(f"✓ Saved embeddings to: {output_path}")

        # Save failed IDs for reference
        if failed_ids:
            failed_path = output_path.with_suffix(".failed.txt")
            with open(failed_path, "w") as f:
                f.write("\n".join(failed_ids))
            print(f"✓ Saved failed IDs to: {failed_path}")

        return True

    except Exception as e:
        print(f"✗ Failed to save embeddings: {e}")
        return False


def main():
    """Main function."""
    print("=" * 80)
    print("OLS4 LLM Embeddings Downloader")
    print("=" * 80)
    print()

    # Paths
    repo_root = Path(__file__).parent.parent
    mapping_csv = repo_root / "cyteonto/data/cell_ontology/cell_to_cell_ontology.csv"
    output_dir = repo_root / "cyteonto/data/embedding/cell_ontology"
    output_file = output_dir / "embeddings_ols4_llm.npz"

    # Check if mapping CSV exists
    if not mapping_csv.exists():
        print(f"Error: Mapping CSV not found at {mapping_csv}")
        print("Please ensure the Cell Ontology data files are present.")
        return 1

    # Load CL terms
    try:
        cl_ids, labels = load_cl_terms(str(mapping_csv))
    except Exception as e:
        print(f"Error loading CL terms: {e}")
        return 1

    # Download embeddings
    success = download_all_embeddings(cl_ids, labels, output_file)

    if success:
        print()
        print("=" * 80)
        print("SUCCESS")
        print("=" * 80)
        print()
        print("Next steps:")
        print("  1. Use these embeddings in CyteOnto:")
        print(f"     embeddings_file_path=Path('{output_file}')")
        print("  2. Compare with LLM-generated embeddings")
        print("  3. Evaluate mapping quality differences")
        print()
        return 0
    else:
        print()
        print("=" * 80)
        print("FAILED")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    sys.exit(main())
