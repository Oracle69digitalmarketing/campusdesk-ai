# Project Architecture

## Overview
The CampusDesk AI system is organized into clear functional layers to promote modularity and ease of development.

### `app/`
- **ingestion/** – Code for loading and normalizing raw data (e.g., student applications, bursary criteria).  
- **retrieval/** – Search and fetch relevant records from processed datasets.  
- **classification/** – Machine‑learning or rule‑based categorisation of user intents.  
- **generation/** – Compose responses in English and Nigerian Pidgin.  
- **voice/** – Text‑to‑speech and speech‑to‑text utilities.  
- **ui/** – Web or CLI interfaces for end‑users.

### `data/`
- **raw/** – Original source files (CSV, JSON, PDFs) – never edited directly.  
- **processed/** – Cleaned, transformed data ready for retrieval.  
- **manifests/** – Metadata describing datasets and their provenance.  
- **evaluation/** – Ground‑truth data for testing classification and generation.

### `models/`
- **classifiers/** – Trained (or placeholder) models for intent detection.  
- **embeddings/** – Vector stores or embedding models used by retrieval.

### `notebooks/`
Exploratory analysis, data cleaning experiments, and prototype modeling.

### `tests/`
Unit and integration tests for each package.

### `docs/`
Documentation, design decisions, and the architecture overview you are reading.

## Design Principles
- **Modularity** – Each sub‑package has a single responsibility and can be developed/tested independently.
- **Provenance** – Raw data never changes; processing scripts record input versions in `data/manifests/`.
- **Extensibility** – Adding new languages or channels (e.g., SMS) only requires new modules under `app/`.

*No real data or policies are included; all examples are fictional.*
