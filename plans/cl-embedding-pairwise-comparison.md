# Plan: Pairwise CL Embedding Comparison Between LLM and OLS4

## Goal

**Ignore author annotations completely.** Compare the two CL embedding sets (LLM-generated vs OLS4) directly by computing pairwise similarities between ALL CL terms across both embedding spaces.

## Option 2 (Preferred): Full Pairwise Similarity Matrix

### Overview

For each CL term, compare its embedding in LLM space to ALL CL term embeddings in OLS4 space:
- Compute full N×N similarity matrix (where N = number of CL terms)
- Apply Gaussian kernel transformation
- Generate clustered confusion matrix
- Summary statistics for diagonal (matched terms) vs off-diagonal

### Data Requirements

**Inputs:**
- `embeddings_gpt-5_text-embedding-3-small.npz` (~2900 CL terms, LLM-generated descriptions)
- `embeddings_ols4_llm.npz` (~2895 CL terms, OLS4 pre-computed)

**Challenge:** The two files may not have identical CL term sets (5 missing in OLS4).

**Solution:** Work with intersection of CL IDs present in both files.

### Algorithm

```python
# 1. Load both embedding sets
llm_data = np.load("embeddings_gpt-5_text-embedding-3-small.npz", allow_pickle=True)
llm_embeddings = llm_data["embeddings"]  # shape: (N_llm, 1536)
llm_ids = llm_data["ontology_ids"]

ols4_data = np.load("embeddings_ols4_llm.npz", allow_pickle=True)
ols4_embeddings = ols4_data["embeddings"]  # shape: (N_ols4, 1536)
ols4_ids = ols4_data["ontology_ids"]

# 2. Find common CL IDs
common_ids = sorted(set(llm_ids) & set(ols4_ids))
print(f"Common CL terms: {len(common_ids)}")

# 3. Reindex to common IDs
llm_indices = [np.where(llm_ids == cid)[0][0] for cid in common_ids]
ols4_indices = [np.where(ols4_ids == cid)[0][0] for cid in common_ids]

llm_common = llm_embeddings[llm_indices]  # shape: (N_common, 1536)
ols4_common = ols4_embeddings[ols4_indices]  # shape: (N_common, 1536)

# 4. Compute pairwise cosine similarity (LLM rows × OLS4 columns)
from sklearn.metrics.pairwise import cosine_similarity
similarity_matrix = cosine_similarity(llm_common, ols4_common)  # shape: (N_common, N_common)

# 5. Apply Gaussian kernel
def gaussian_hill(x, center=1, width=0.25, amplitude=1):
    return amplitude * np.exp(-((x - center) ** 2) / (2 * width**2))

similarity_matrix_kernel = gaussian_hill(similarity_matrix)

# 6. Extract diagonal (matched terms: same CL ID in both embeddings)
diagonal_scores = np.diag(similarity_matrix_kernel)

# 7. Summary statistics
print(f"Diagonal (matched terms):")
print(f"  Mean: {diagonal_scores.mean():.3f}")
print(f"  Median: {np.median(diagonal_scores):.3f}")
print(f"  Std: {diagonal_scores.std():.3f}")
print(f"  Min: {diagonal_scores.min():.3f}")
print(f"  Max: {diagonal_scores.max():.3f}")

# Off-diagonal (cross-term similarities)
off_diagonal_mask = ~np.eye(len(common_ids), dtype=bool)
off_diagonal_scores = similarity_matrix_kernel[off_diagonal_mask]

print(f"\nOff-diagonal (cross-term):")
print(f"  Mean: {off_diagonal_scores.mean():.3f}")
print(f"  Median: {np.median(off_diagonal_scores):.3f}")
print(f"  Max: {off_diagonal_scores.max():.3f}")
```

### Clustered Confusion Matrix

```python
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

# Convert similarity to distance for clustering
distance_matrix = 1 - similarity_matrix_kernel

# Hierarchical clustering on LLM embeddings
linkage_matrix = linkage(squareform(distance_matrix), method='average')

# Reorder matrix by clusters
from scipy.cluster.hierarchy import dendrogram
dendro = dendrogram(linkage_matrix, no_plot=True)
cluster_order = dendro['leaves']

# Reorder similarity matrix
similarity_clustered = similarity_matrix_kernel[cluster_order, :][:, cluster_order]
common_ids_clustered = [common_ids[i] for i in cluster_order]

# Plot heatmap
import seaborn as sns
import matplotlib.pyplot as plt

plt.figure(figsize=(20, 20))
sns.heatmap(
    similarity_clustered,
    cmap='RdYlGn',
    vmin=0, vmax=1,
    xticklabels=[get_cl_label(cid) for cid in common_ids_clustered],
    yticklabels=[get_cl_label(cid) for cid in common_ids_clustered],
    cbar_kws={'label': 'Similarity (Gaussian kernel)'}
)
plt.xlabel('OLS4 CL Terms')
plt.ylabel('LLM CL Terms')
plt.title('Clustered Pairwise Similarity: LLM vs OLS4 Embeddings')
plt.tight_layout()
plt.savefig('cl_embedding_comparison_clustered.png', dpi=150)
plt.show()
```

### Analysis Sections

#### 1. Diagonal Analysis (Matched Terms)

For each CL term, how similar is its LLM embedding to its OLS4 embedding?

```python
# Distribution of diagonal scores
plt.figure(figsize=(10, 6))
plt.hist(diagonal_scores, bins=50, edgecolor='black')
plt.xlabel('Similarity Score (Gaussian kernel)')
plt.ylabel('Frequency')
plt.title('Distribution of Matched Term Similarities (LLM vs OLS4)')
plt.axvline(diagonal_scores.mean(), color='red', linestyle='--', label=f'Mean: {diagonal_scores.mean():.3f}')
plt.legend()
plt.show()

# Low-similarity matched terms
low_threshold = 0.5
low_similarity_terms = [(common_ids[i], diagonal_scores[i]) for i in range(len(common_ids)) if diagonal_scores[i] < low_threshold]
print(f"\nTerms with low matched similarity (<{low_threshold}):")
for cl_id, score in sorted(low_similarity_terms, key=lambda x: x[1]):
    print(f"  {cl_id} ({get_cl_label(cl_id)}): {score:.3f}")
```

#### 2. Off-Diagonal Analysis (Cross-Term Confusion)

Are there CL terms that are more similar across embeddings than the matched term?

```python
# For each LLM term, find its best OLS4 match
best_ols4_matches = np.argmax(similarity_matrix_kernel, axis=1)
best_scores = np.max(similarity_matrix_kernel, axis=1)

# Compare to diagonal
mismatches = best_ols4_matches != np.arange(len(common_ids))
print(f"Terms where best OLS4 match != same term: {mismatches.sum()}/{len(common_ids)}")

# Show examples
for i in np.where(mismatches)[0][:10]:
    llm_term = common_ids[i]
    ols4_best = common_ids[best_ols4_matches[i]]
    print(f"  LLM: {llm_term} ({get_cl_label(llm_term)})")
    print(f"    Best OLS4 match: {ols4_best} ({get_cl_label(ols4_best)}), score: {best_scores[i]:.3f}")
    print(f"    Diagonal (correct match): {diagonal_scores[i]:.3f}")
    print()
```

#### 3. Correlation Analysis

```python
# For matched terms, how correlated are the similarity profiles?
from scipy.stats import spearmanr, pearsonr

correlations = []
for i in range(len(common_ids)):
    llm_profile = similarity_matrix_kernel[i, :]  # LLM term's similarity to all OLS4 terms
    ols4_profile = similarity_matrix_kernel[:, i]  # OLS4 term's similarity to all LLM terms

    corr, _ = spearmanr(llm_profile, ols4_profile)
    correlations.append(corr)

print(f"Average correlation between LLM and OLS4 similarity profiles: {np.mean(correlations):.3f}")

# Low-correlation terms (embeddings capture different aspects)
low_corr_threshold = 0.5
low_corr_terms = [(common_ids[i], correlations[i]) for i in range(len(common_ids)) if correlations[i] < low_corr_threshold]
print(f"\nTerms with low correlation (<{low_corr_threshold}):")
for cl_id, corr in sorted(low_corr_terms, key=lambda x: x[1])[:20]:
    print(f"  {cl_id} ({get_cl_label(cl_id)}): {corr:.3f}")
```

### Viability Assessment

**Computational Feasibility:**
- Matrix size: ~2900 × ~2900 = 8.4M entries
- Float32: 8.4M × 4 bytes = 33.6 MB (easily fits in memory)
- Cosine similarity computation: Fast with sklearn (optimized BLAS)
- **Verdict: ✓ Viable**

**Visualization Challenges:**
- Heatmap with 2900×2900 cells is large but doable
- Clustering will group similar terms together
- Can zoom into regions of interest
- **Verdict: ✓ Viable with clustering**

### Notebook Structure

```
# Compare CL Embeddings: LLM vs OLS4 (Pairwise Analysis)

## 1. Setup
- Imports
- Load both embedding files
- Load CL ID to label mapping

## 2. Data Preparation
- Find common CL IDs
- Reindex both embedding sets
- Report statistics (total, common, missing)

## 3. Compute Pairwise Similarity Matrix
- Cosine similarity
- Apply Gaussian kernel
- Shape and memory usage

## 4. Diagonal Analysis (Matched Terms)
- Distribution plot
- Summary statistics
- Low-similarity terms table

## 5. Off-Diagonal Analysis (Cross-Term)
- Best match analysis
- Mismatches table
- Off-diagonal statistics

## 6. Correlation Analysis
- Similarity profile correlation
- Low-correlation terms

## 7. Clustered Heatmap
- Hierarchical clustering
- Reordered heatmap
- Interpretation

## 8. Export Results
- Save similarity matrix (NPZ)
- Save summary statistics (CSV)
- Save figures

## 9. Conclusions
- Key findings
- Embedding quality assessment
- Recommendations
```

### Summary Statistics Output

**Table 1: Matched Term Similarity (Diagonal)**
```
Metric                Value
Mean                  0.856
Median                0.891
Std                   0.124
Min                   0.234
Max                   0.987
< 0.5 count           127 / 2895
< 0.7 count           342 / 2895
```

**Table 2: Cross-Term Similarity (Off-Diagonal)**
```
Metric                Value
Mean                  0.312
Median                0.298
Max                   0.876
95th percentile       0.567
```

**Table 3: Mismatch Analysis**
```
Metric                                        Value
Terms where best match != same term           234 / 2895 (8.1%)
Average score difference (best - diagonal)    0.043
```

## Recommendation

**Option 2 is viable and preferred.** It provides:
1. ✓ Complete comparison (not just test terms)
2. ✓ Identifies systematic differences between embeddings
3. ✓ Reveals which CL terms are poorly represented
4. ✓ Computationally feasible
5. ✓ Rich visualizations possible

Create new notebook: `notebooks/compare_cl_embeddings_pairwise.ipynb`