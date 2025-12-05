# Plan: Use CyteOnto's Low-Level Matcher Instead of Custom Code

## Goal

Replace the custom `compare_embeddings_simple()` function with CyteOnto's built-in `CyteOntoMatcher` component to leverage the existing implementation while avoiding unwanted LLM description generation.

## Current Custom Implementation

```python
def compare_embeddings_simple(test_terms, cl_embeddings_path, ...):
    # Load CL embeddings
    # Embed test terms with OpenAI
    # Compute cosine similarity
    # Apply Gaussian kernel
    # Return best matches
```

## Proposed: Use CyteOntoMatcher

### Architecture

`CyteOntoMatcher` (in `cyteonto/matcher/matcher.py`) provides:
- `match_embeddings_to_ontology()` - Matches query embeddings to CL embeddings
- `find_closest_ontology_terms()` - Returns top-k matches with similarity scores
- Uses `OntologySimilarity` for Gaussian kernel transformation

### Implementation Approach

```python
from cyteonto.matcher import CyteOntoMatcher
from cyteonto.models.embeddings import generate_embeddings
from cyteonto.models.config import EMBDModelConfig
from openai import OpenAI

# Initialize matcher with CL embeddings
matcher = CyteOntoMatcher(
    embeddings_file_path=cl_embeddings_path,
    base_data_path=Path("../cyteonto/data"),
    embedding_model="text-embedding-3-small",
    embedding_provider="openai"
)

# Generate embeddings for test terms (no descriptions!)
embd_config = EMBDModelConfig(
    model="text-embedding-3-small",
    provider="openai"
)

# Option A: Use generate_embeddings helper
from cyteonto.models.embeddings import generate_embeddings
test_embeddings = await generate_embeddings(test_terms, embd_config)

# Option B: Use OpenAI directly (simpler, no async)
client = OpenAI()
response = client.embeddings.create(input=test_terms, model="text-embedding-3-small")
test_embeddings = np.array([item.embedding for item in response.data])

# Match using CyteOnto's matcher
matches = matcher.find_closest_ontology_terms(
    query_embeddings=test_embeddings,
    top_k=1,
    min_similarity=0.0  # Return best match regardless of score
)

# Extract results
matched_ids = [match[0]['ontology_id'] for match in matches]
matched_scores = [match[0]['similarity'] for match in matches]
```

### Benefits

1. ✓ **Uses official implementation** - Leverages CyteOnto's tested code
2. ✓ **Consistent with library** - Same Gaussian kernel, same similarity calculation
3. ✓ **Maintained** - Updates to CyteOnto automatically apply
4. ✓ **No description generation** - We control embedding generation

### Potential Issues

1. **Initialization complexity** - Matcher requires more setup than custom function
2. **Async/sync mixing** - Some CyteOnto helpers are async
3. **Hidden behavior** - May have caching or other side effects

### Recommendation

**Use custom function for now**, but consider `CyteOntoMatcher` if:
- We need more advanced matching features (top-k, threshold filtering)
- We want to leverage ontology hierarchy similarity
- We need to integrate deeply with CyteOnto's workflow

For simple embedding comparison, the custom function is clearer and more direct.

## Files Referenced

- `cyteonto/matcher/matcher.py` - CyteOntoMatcher class
- `cyteonto/models/embeddings.py` - generate_embeddings helper
- `cyteonto/ontology/similarity.py` - Gaussian kernel implementation
