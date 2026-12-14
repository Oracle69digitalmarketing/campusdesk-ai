# CampusDesk AI

A bilingual (English / Nigerian Pidgin) campus bursary helpdesk prototype.

## Project Structure
```
app/
    ingestion/
    retrieval/
    classification/
    generation/
    voice/
    ui/

data/
    raw/
    processed/
    manifests/
    evaluation/

models/
    classifiers/
    embeddings/

notebooks/
tests/

docs/
```

The repository contains only the skeleton of the system; implementation will be added incrementally.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Next Steps
- Implement ingestion pipelines.
- Add retrieval and classification logic.
- Develop UI and voice interfaces.
