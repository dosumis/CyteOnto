# Notebooks Guide

A quick guide to the notebooks in this directory.

- [quick_tutorial.ipynb](quick_tutorial.ipynb): Intro tutorial showing basic CyteOnto setup and mapping workflow.
- [adv_tutorial.ipynb](adv_tutorial.ipynb): Advanced tutorial covering deeper configuration and usage patterns.
- [map_terms_to_cl.ipynb](map_terms_to_cl.ipynb): Standard mapping notebook using OpenAI embeddings with automatic caching and optional regeneration.
- [map_terms_to_cl_kimi_descriptions.ipynb](map_terms_to_cl_kimi_descriptions.ipynb): Copy of the standard mapping notebook that generates ontology embeddings from precomputed descriptions (Kimi/K2) and caches them.
- [map_abbrev_terms_to_cl.ipynb](map_abbrev_terms_to_cl.ipynb): Maps abbreviation-style author terms to CL using precomputed ontology embeddings (gpt-5/text-embedding-3-small); includes heavyweight `compare_batch` and lighter direct mapping options.
- [compare_embedding_methods.ipynb](compare_embedding_methods.ipynb): Compares different embedding providers/models for Cell Ontology mapping.
- [compare_cl_embeddings_pairwise.ipynb](compare_cl_embeddings_pairwise.ipynb): Pairwise comparison of CL embeddings (LLM vs OLS4) with similarity analyses.
