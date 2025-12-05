# Update CyteOnto CL Data to Latest OLS4 Version

## Status - Previously Completed Tasks
- ✓ Created `docs/CUSTOM_EMBEDDINGS.md` - Comprehensive custom embeddings guide
- ✓ Created `scripts/test_ols4_v2_embeddings.py` - Successfully found OLS4 v2 LLM embeddings API
- ✓ Created `scripts/download_ols4_embeddings.py` - Downloaded 2895/2900 embeddings (5 transient failures)
- ✓ Created `notebooks/compare_embedding_methods.ipynb` - Comparison notebook (uses cached only)
- ✓ Created `scripts/check_failed_cl_ids.py` - Investigated failed IDs (all embeddings exist, just transient errors)

## Current Task: Compare OLS4 vs LLM-Generated Embeddings

**Note**: CL data update task (fetching descendants of CL:0000000) is saved for later. Proceeding with current data despite slight version mismatch.

### Update compare_embedding_methods Notebook

**File**: `notebooks/compare_embedding_methods.ipynb`

**Changes needed**:
1. Update Method 1 (LLM) to explicitly use `embeddings_gpt-5_text-embedding-3-small.npz`
2. Keep Method 2 (OLS4) using `embeddings_ols4_llm.npz` (already correct)
3. Simplify notebook to focus on these two methods only
4. Remove or simplify Method 3 (custom embeddings) section

**Current files to compare**:
- `embeddings_gpt-5_text-embedding-3-small.npz` (27M, LLM-generated descriptions)
- `embeddings_ols4_llm.npz` (14M, OLS4 pre-computed embeddings, 2895/2900 terms)

## Paused Task: Update Local CL Data with Latest Cell Types from OLS4

### Problem Statement

**Issue**: Local CL data (`cyteonto/data/cell_ontology/cell_to_cell_ontology.csv`) contains ~2900 unique CL IDs, which appears to be outdated compared to the latest Cell Ontology in OLS4.

**Investigation findings**:
- Downloaded OLS4 embeddings for 2895/2900 terms (5 failures)
- The 5 "failed" IDs actually DO have embeddings in OLS4 (transient network/rate-limit errors during download)
- Initial count of 18,961 CL "classes" in OLS4 was INCORRECT - this includes imported terms from other ontologies
- **Correct approach**: Fetch only descendants of `CL:0000000` (cell) to get actual cell types

**Goal**: Update local CL data to include all current cell type descendants from the latest OLS4 Cell Ontology

## Implementation Plan

### Approach: Fetch All Cell Type Descendants from OLS4

Use OLS4 v2 API to get all descendants of `CL:0000000` (cell), which will give us:
- Only actual cell types (not imported terms)
- Latest version from OLS4
- All metadata (labels, synonyms, definitions)

### Step 1: Create Script to Fetch CL Descendants

**File**: `scripts/fetch_cl_descendants.py`

**API Endpoint**:
```
GET https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{double_encoded_iri}/descendants
```

**Functionality**:
1. Fetch all descendants of CL:0000000 (cell) from OLS4
2. Handle pagination (OLS4 API returns paginated results)
3. Extract for each term:
   - CL ID (from IRI)
   - Primary label
   - Synonyms (if available)
   - Definition (if available)
   - isObsolete flag (exclude obsolete terms)
4. Export to CSV format matching current structure:
   - `ontology_id`: CL ID (e.g., "CL:0000084")
   - `label`: Term label (e.g., "T cell")
   - Multiple rows for synonyms (matching current CSV structure)

**Key considerations**:
- Double URL encode the CL:0000000 IRI: `http://purl.obolibrary.org/obo/CL_0000000`
- Filter out obsolete terms (`isObsolete: true`)
- Rate limiting: Add delays between requests
- Handle pagination using `_links.next` from API response

### Step 2: Compare Old vs New CL Data

Before replacing, analyze differences:
1. Terms in old CSV but not in new (removed/obsolete)
2. Terms in new but not in old (newly added)
3. Total count comparison

**Create**: `scripts/compare_cl_versions.py`

### Step 3: Download Complete OLS4 Embeddings

Update existing `scripts/download_ols4_embeddings.py` to:
1. Read from the NEW CL CSV (with all descendants)
2. Fetch embeddings for ALL terms (not just the old 2900)
3. Retry the 5 previously failed IDs (confirmed to have embeddings)
4. Save updated NPZ file with complete embeddings

### Step 4: Update Data Files

**Files to update**:
- `cyteonto/data/cell_ontology/cell_to_cell_ontology.csv` - New CL data
- `cyteonto/data/embedding/cell_ontology/embeddings_ols4_llm.npz` - Complete embeddings

**Backup strategy**:
- Save old CSV as `cell_to_cell_ontology.csv.backup`
- Save old embeddings as `embeddings_ols4_llm.npz.backup`

## API Testing

Need to verify OLS4 descendants endpoint works:
```python
import urllib.parse
import requests

# Test with CL:0000000 (cell)
iri = "http://purl.obolibrary.org/obo/CL_0000000"
encoded = urllib.parse.quote(urllib.parse.quote(iri, safe=''), safe='')
url = f"https://www.ebi.ac.uk/ols4/api/v2/ontologies/cl/classes/{encoded}/descendants"

response = requests.get(url)
# Check: pagination, field names, total count
```

## Critical Files

### To Create:
- `scripts/fetch_cl_descendants.py` - Fetch all cell type descendants from OLS4
- `scripts/compare_cl_versions.py` - Compare old vs new CL data
- `scripts/update_ols4_embeddings.py` - Re-download with new complete list

### To Modify:
- `cyteonto/data/cell_ontology/cell_to_cell_ontology.csv` - Replace with latest
- `cyteonto/data/embedding/cell_ontology/embeddings_ols4_llm.npz` - Complete embeddings

### Existing Scripts to Reference:
- `scripts/download_ols4_embeddings.py` - Already has embedding fetch logic (reuse)
- `scripts/check_failed_cl_ids.py` - Already has CL ID checking logic

## Questions to Resolve

1. **CSV Format**: Should we maintain exact same structure as current CSV (multiple rows for synonyms)?
2. **Obsolete Terms**: Completely exclude or flag them?
3. **Backup Strategy**: Keep old files or just version control?
4. **Scope**: Just update the data files, or also re-generate LLM descriptions for new terms?
