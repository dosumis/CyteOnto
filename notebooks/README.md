# Notebooks Guide

A quick guide to the notebooks in this directory.

## CL Primary Label Lookup

Notebooks use `cl_primary_labels.json` for displaying Cell Ontology primary labels (not synonyms).

**To refresh the lookup from OLS4:**
```bash
python generate_cl_lookup.py
```

This fetches the latest primary labels directly from OLS4 API (currently 3,496 terms). The script filters for Cell Ontology terms where `is_defining_ontology` is true.

## CyteOnto Tutorials

- [quick_tutorial.ipynb](quick_tutorial.ipynb): Intro tutorial showing basic CyteOnto setup and mapping workflow.
- [adv_tutorial.ipynb](adv_tutorial.ipynb): Advanced tutorial covering deeper configuration and usage patterns.

## CellSem experiments

- [map_abbrev_terms_to_cl.ipynb](map_abbrev_terms_to_cl.ipynb): Uses full cyteonto pipeline to map author terms to CL using llm generated descriptions for CL and query terms to generate embeddings (CL embeddings are gpt-5/text-embedding-3-small generated from CyteOnto cached kimi-k2 descriptions); includes heavyweight `compare_batch` that uses multiple algorithms and lighter direct mapping options.  Examples are abbreviations. START HERE IF YOU WANT TO TEST YOUR OWN SET OF TERMS/ANNOTATIONS.

- [compare_embedding_methods.ipynb](compare_embedding_methods.ipynb): Compares different embedding providers/models for Cell Ontology mapping (OLS4 + CyteOnto descriptions).  Mappings uses embeddings of author labels only and compares using cosine + gaussian hill.

- [compare_cl_embeddings_pairwise.ipynb](compare_cl_embeddings_pairwise.ipynb): Pairwise comparison of CL embeddings (CyteOnto LLM vs OLS4) with similarity analyses.

- [map_terms_to_cl_kimi_descriptions.ipynb](map_terms_to_cl_kimi_descriptions.ipynb): Generates ontology embeddings (gpt-5/text-embedding-3-small() from precomputed descriptions (Kimi/K2) and caches them. Also attempts some simple mapping on name embeddings

## Archive / scratch

- [map_terms_to_cl.ipynb](map_terms_to_cl.ipynb): Standard mapping notebook using OpenAI embeddings with automatic caching and optional regeneration.
≈