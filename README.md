# CampusDesk AI

CampusDesk AI is a bilingual (English / Nigerian Pidgin) campus bursary helpdesk prototype for Federal University of Aderin. It answers bursary-related questions using approved bursary notice documents, with intent classification, evidence-ranked retrieval, grounded response generation (with citations and safe abstention), and a simulated voice workflow.

## 1. Project Overview and Problem Statement

Students often struggle to find accurate bursary information across multiple notices (eligibility, deadlines, required documents, fees, and amendments). Manual searching is slow and error-prone, especially when policies change (for example amended CGPA rules) and when users ask questions in Nigerian Pidgin. CampusDesk AI addresses this by providing a document-grounded question-answering workflow that retrieves evidence from approved bursary records and returns cited, bilingual responses or abstains when evidence is insufficient.

## 2. Project Objectives and Intended Users

**Objectives**
- Provide bilingual bursary support in English and Nigerian Pidgin.
- Classify user intent (deadlines, eligibility, required documents, fees).
- Retrieve top evidence passages from approved bursary documents.
- Handle amendment-aware retrieval (newer amendment overrides conflicting earlier guidance).
- Generate grounded answers with citations and abstain safely when unsupported.
- Support a voice-oriented workflow (transcription input + speech synthesis output wrappers).
- Evaluate the system with automated tests and an end-to-end bilingual evaluation set.

**Intended users**
- Prospective and current students seeking bursary guidance.
- Student support/helpdesk staff prototyping an AI-assisted bursary desk.
- Course/project evaluators reviewing the implementation, evidence, and reproducibility.

## 3. Features and Capabilities

- PDF/CSV ingestion and passage building with provenance metadata.
- Bilingual intent dataset (120 samples, EN/PCM) with deterministic family-level splits.
- TF-IDF + Logistic Regression baseline intent classifier (trained checkpoint included).
- Hugging Face transformer fine-tuning workflow (DistilBERT) prepared for Colab/GPU execution.
- Intent-aware top-k passage retrieval with amendment handling and evidence trace.
- Grounded bilingual response generation (English/Nigerian Pidgin) with citations.
- Safe abstention when evidence is missing/insufficient.
- Simulated voice STT/TTS wrappers for offline testing.
- End-to-end orchestrator (`CampusDeskUI`) combining classification, retrieval, generation, and optional voice.
- Automated test suite (55 tests) and end-to-end evaluation report (24 prompts + 4 voice test records).

## 4. System Architecture

CampusDesk AI follows a modular pipeline:

1. **Student input** (text or voice transcript/audio metadata)
2. **Speech-to-text (voice path)** transcribes/accepts transcript input
3. **Language and intent classification** detects language/intent
4. **Notice retrieval** searches the passage index
5. **Evidence ranking and top-3 selection** ranks passages (intent-aware + amendment-aware)
6. **Grounded response generation** composes answer from selected evidence
7. **Citation and evidence validation** attaches citations and enforces abstention when unsupported
8. **English or Nigerian Pidgin response** returned to student (optional TTS)

Supporting components include the notice corpus/source manifest, passage index/metadata, TF-IDF baseline classifier, Hugging Face classifier workflow, and the evaluation/testing layer.

## 5. Architecture Diagram (Mermaid)

```mermaid
flowchart TD
    A[Student] --> B[Text or Voice Input]
    B -->|Voice path| C[Speech-to-Text]
    B -->|Text path| D[Language and Intent Classification]
    C --> D
    D --> E[Notice Retrieval]
    E --> F[Evidence Ranking and Top-3 Selection]
    F --> G[Grounded Response Generation]
    G --> H[Citation and Evidence Validation]
    H --> I[English or Nigerian Pidgin Response]
    I --> J[Student]

    K[Notice Corpus and Source Manifest] --> E
    L[Passage Index and Metadata] --> E
    M[TF-IDF Baseline Classifier] --> D
    N[Hugging Face Classifier Workflow] --> D
    O[Evaluation and Testing Layer] -. validates .-> D
    O -. validates .-> E
    O -. validates .-> G
    O -. validates .-> H
```

## 6. Major Architecture Components

- **`app/ingestion/`**: Extracts text from PDFs/CSV (`extractor.py`), normalizes content (`parser.py`), builds passage records (`passage_builder.py`), and runs the ingestion pipeline (`pipeline.py`).
- **`data/manifests/bursary_source_manifest.json`**: Source-of-truth provenance manifest (document IDs, versions, authority, dates, amendment relationships, reuse permissions).
- **`data/processed/`**: Normalized documents, chunked passages, and the labelled intent dataset/split report used by retrieval and classification.
- **`app/classification/baseline.py`**: TF-IDF + Logistic Regression baseline intent classifier with train/select/evaluate/load/predict utilities.
- **`app/classification/hf_classifier.py`**: Hugging Face transformer workflow wrapper/config (DistilBERT) for Colab/GPU fine-tuning; includes a generated runnable training script.
- **`app/retrieval/engine.py`**: Intent-aware lexical retrieval over passages, amendment-aware filtering/ranking, top-k selection, and evidence trace.
- **`app/generation/generator.py`**: Bilingual response generator (EN/PCM) that grounds answers in retrieved passages, adds citations, and abstains when evidence is insufficient.
- **`app/voice/audio.py`**: Simulated STT/TTS wrappers for offline testing (transcript/audio metadata interfaces).
- **`app/ui/interface.py`**: `CampusDeskUI` orchestrator that runs the full query flow end-to-end.
- **`app/evaluation/e2e_eval.py`**: End-to-end evaluation runner for 24 bilingual prompts and voice test records.
- **`tests/`**: Pytest suite covering ingestion, dataset integrity, baseline classifier, retrieval, generation, voice, and UI orchestration.

## 7. Technology Stack and Model Identifiers

**Language / runtime**
- Python 3 (tested in a Python 3.12 environment)

**Core libraries (runtime/tests)**
- `pypdf` (PDF extraction)
- `scikit-learn` (TF-IDF + Logistic Regression baseline)
- `joblib`, `numpy` (model persistence/numerics)
- `pytest` (tests)
- `pydantic`, `python-dotenv` (project dependencies listed in `requirements.txt`)

**Model identifiers**
- **Baseline (trained, included):** TF-IDF (word + char_wb) + Logistic Regression (`scikit-learn`), artifacts in `models/classifiers/tfidf_logistic_regression/`.
- **Transformer workflow (prepared, not executed locally):** `distilbert-base-uncased` (Hugging Face Transformers workflow in `app/classification/hf_classifier.py` / `scripts/train_hf_transformer.py`).

**Optional (for HF training only, not required for baseline/tests)**
- `torch`, `transformers`, `datasets`, `accelerate` (Colab/GPU environment)

## 8. Repository Structure

```text
.
├── README.md
├── FINAL_ACCEPTANCE_REPORT.md
├── IMPLEMENTATION_STATUS.md
├── SUBMISSION_MANIFEST.md
├── submission_manifest.json
├── requirements.txt
├── .gitignore
├── app/
│   ├── classification/      # TF-IDF baseline + HF classifier workflow
│   ├── evaluation/          # End-to-end evaluation runner
│   ├── generation/          # Grounded bilingual response generator
│   ├── ingestion/           # PDF/CSV extraction, parsing, passage builder, pipeline
│   ├── retrieval/           # Intent-aware ranking, amendment handling, evidence trace
│   ├── ui/                  # End-to-end helpdesk orchestrator
│   └── voice/               # Simulated STT/TTS wrappers
├── data/
│   ├── raw/                 # Source bursary PDFs/CSV (BUR-001..BUR-008)
│   ├── manifests/           # Source provenance manifest
│   ├── processed/           # Normalized docs, passages, intent dataset & report
│   └── evaluation/          # Baseline metrics/predictions and E2E report
├── models/
│   └── classifiers/
│       └── tfidf_logistic_regression/   # Trained baseline checkpoint + config/metadata
├── scripts/
│   └── train_hf_transformer.py          # HF training workflow script (Colab/GPU)
└── tests/                   # Pytest suite
```

## 9. Installation and Environment Setup

### Prerequisites
- Python 3.10+ (3.12 recommended)
- `pip` and `venv`

### Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Notes:
- The baseline classifier, retrieval, generation, tests, and E2E evaluation run with the packages in `requirements.txt`.
- Hugging Face transformer training requires additional packages (`torch`, `transformers`, `datasets`, `accelerate`) and a GPU/Colab environment (see Section 14).

## 10. Application Launch Instructions

This repository currently provides a programmatic/orchestrator interface (no production web server). Run commands from the repository root.

### Run the end-to-end orchestrator (Python)
```bash
PYTHONPATH=. python - <<'PY'
from app.ui.interface import CampusDeskUI

ui = CampusDeskUI()
result = ui.process_query("When is the bursary application deadline?", include_audio=False)
print(result["generation"]["response"])
print(result["generation"]["citations"])
PY
```

### Run ingestion pipeline (regenerate processed artifacts)
```bash
PYTHONPATH=. python -m app.ingestion.pipeline
```

### Run end-to-end evaluation
```bash
PYTHONPATH=. python app/evaluation/e2e_eval.py
```

## 11. Dataset and Source-Document Provenance

### Source documents
The system uses 8 bursary source files in `data/raw/`:
- `BUR-001.pdf` — Bursary Eligibility Criteria and Requirements (v1.0, 2024-09-01)
- `BUR-002.pdf` — Bursary Application Deadline and Submission Guidelines (v1.0, 2024-09-30)
- `BUR-003.pdf` — Bursary Fees, Payment Instructions and Refund Policy (v1.0, 2024-09-01)
- `BUR-004.csv` — Bursary Application Document Checklist (v1.1, 2024-10-15)
- `BUR-005.pdf` — Amended Bursary Eligibility Criteria (v2.0, 2025-02-01; partial amendment of BUR-001)
- `BUR-006.pdf` — Bilingual Bursary Application Guidelines (English & Nigerian Pidgin) (v1.0, 2024-11-01)
- `BUR-007.pdf` — Bursary Selection Committee Decision Timeline (v1.0, 2024-09-01)
- `BUR-008.pdf` — Bursary Recipient Handbook 2024/25 (v1.2, 2024-10-01)

### Provenance manifest
- Authoritative provenance is recorded in `data/manifests/bursary_source_manifest.json`.
- Manifest fields include document ID/title, filename/format, version, publication date, issuing authority, reuse permission, source status, and amendment relationship.
- Issuing authority (per manifest): `Federal University of Aderin, Bursary Office`.
- Reuse permission (per manifest): `Reusable with attribution`.

**Provenance note:** The manifest marks these as reusable synthetic bursary documents for the project corpus. They should not be described as official university publications or student-authored notices.

## 12. Intent Classification Workflow

### Intents
- `deadlines`
- `eligibility`
- `required_documents`
- `fees`

### Dataset
- File: `data/processed/intent_dataset.json` (CSV export also provided)
- Total samples: **120** (60 English, 60 Nigerian Pidgin)
- Balanced by intent/language: **15 EN + 15 PCM per intent** (30 per intent)
- Family-level deterministic split (seed `20260514`): **80 train / 20 validation / 20 test**
- Split integrity checks (from `data/processed/intent_dataset_report.json`): no family overlap, no duplicate texts, no invalid/missing fields, both languages present in every split.

### Inference flow
1. User query is passed to `app.classification.baseline.predict_intent()` (or the UI orchestrator).
2. Baseline model predicts one intent label and confidence.
3. Predicted intent is passed to retrieval for intent-aware ranking.

## 13. TF-IDF Baseline Configuration and Actual Metrics

### Baseline model
- Type: TF-IDF + Logistic Regression (`scikit-learn`)
- Artifact path: `models/classifiers/tfidf_logistic_regression/`
- Config highlights (`config.json` / `metadata.json`):
  - Vectorizer: `FeatureUnion(word_tfidf + char_wb_tfidf)`
  - Word n-grams: `(1, 2)`
  - Char n-grams: `(3, 5)` (`char_wb`)
  - Classifier: `LogisticRegression` (`alpha/C=1.0`, `max_iter=1000`, `random_seed=42`)
  - Selection metric: validation macro-F1 then accuracy

### Actual baseline results (from `data/evaluation/baseline_metrics.json`)
- **Validation (20 samples):** Accuracy `1.0000`, Macro-F1 `1.0000`
- **Test (20 samples):** Accuracy `0.7500`, Macro-F1 `0.7189`

Per-intent test metrics:
| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| deadlines | 1.0000 | 0.5000 | 0.6667 | 4 |
| eligibility | 0.6250 | 0.8333 | 0.7143 | 6 |
| required_documents | 0.6667 | 0.5000 | 0.5714 | 4 |
| fees | 0.8571 | 1.0000 | 0.9231 | 6 |

Test language breakdown (descriptive only; small sample):
- EN: Accuracy `0.8000`, Macro-F1 `0.7708` (n=10)
- PCM: Accuracy `0.7000`, Macro-F1 `0.6726` (n=10)

**Interpretation note:** The dataset is small and the test split is only 20 samples; metrics are reported as measured but should not be over-interpreted as production performance.

## 14. Hugging Face Training Workflow and Actual Execution Status

### Prepared workflow (in repo)
- Script: `scripts/train_hf_transformer.py`
- Workflow/config wrapper: `app/classification/hf_classifier.py`
- Model identifier: `distilbert-base-uncased`
- Intended training settings (from workflow): lr `2e-5`, batch size `8`, epochs `3`, max length `128`, seed `42`, metric `macro_f1`

### Actual execution status
- **Not executed locally in this environment.**
- **No Hugging Face fine-tuned checkpoint was produced locally.**
- Reason: offline container constraints / no local PyTorch+Transformers GPU execution in this workspace.

### How to run (Colab/GPU)
```bash
pip install torch transformers datasets accelerate scikit-learn joblib pypdf pytest
PYTHONPATH=. python scripts/train_hf_transformer.py
```
The workflow script generates/runs the HF training flow defined in `app/classification/hf_classifier.py` and is intended to save a fine-tuned model under `models/classifiers/huggingface_transformer/` when executed in a compatible environment.

## 15. Retrieval and Top-Three Evidence Selection

- Retrieval implementation: `app/retrieval/engine.py`
- Input: user query (+ optional detected intent)
- Corpus: `data/processed/passages.json` (chunked passages with document/section metadata)
- Method: lexical overlap scoring with intent-aware boosts and document/section heuristics
- Output: top-k passages (default `k=3`), evidence trace, applied amendment IDs, and `sufficient_evidence` flag

The retriever returns passage metadata (document ID/title, section, page range, source filename, amendment relationship) to support citation and auditability.

## 16. Amendment Handling and Cross-Document Retrieval

- Source amendment relationship is declared in `data/manifests/bursary_source_manifest.json`:
  - `BUR-005` is a `partial_amendment_of` `BUR-001` (effective 2025-02-01).
- Retrieval applies amendment-aware filtering/ranking so amended eligibility/CGPA guidance is prioritized over superseded BUR-001 guidance for overlapping sections.
- Retrieval still preserves non-conflicting information and can surface evidence across multiple documents (cross-document retrieval) when relevant.

## 17. Grounded Answer Generation, Citations and Abstention

- Generation implementation: `app/generation/generator.py`
- The generator uses retrieved passages (not free-form hallucinated facts) to compose a response.
- Responses include citations to source documents/sections (evidence-backed output).
- If retrieval evidence is insufficient, the system **abstains** with a safe fallback message asking the user to consult official channels.

This behavior is covered by automated tests (including abstention and amendment-aware generation cases).

## 18. English and Nigerian Pidgin Support

- Query language is detected with lightweight heuristics (EN/PCM).
- Generation supports both English (`en`) and Nigerian Pidgin (`pcm`) responses.
- The intent dataset includes parallel EN/PCM examples for the same family scenarios.
- End-to-end evaluation includes bilingual scenario pairs (English + Pidgin).

## 19. Voice Input, Transcription and Editable Transcript Workflow

- Voice implementation: `app/voice/audio.py` (simulated wrappers for offline/local testing)
- **STT (speech-to-text):** `transcribe_audio(...)` accepts a transcript or audio path and returns transcript/confidence metadata (simulated).
- **Editable transcript workflow:** the UI/orchestrator accepts text queries (`process_query(query=...)`), so a transcribed transcript can be reviewed/edited by the user before submission.
- **TTS (text-to-speech):** `synthesize_speech(...)` returns audio metadata (format/duration/status) for a generated response.

No production ASR/TTS model is bundled; voice components are interface-level/simulated for reproducible offline testing.

## 20. Evaluation Methodology and Actual Results

### Automated tests
- Command: `PYTHONPATH=. python -m pytest`
- Result (verified): **55 passed**

### End-to-end bilingual evaluation
- Script: `app/evaluation/e2e_eval.py`
- Report: `data/evaluation/e2e_evaluation_report.json`
- Scenario set: 12 bilingual scenario pairs (**24 prompts**) + 4 voice test records

Actual E2E metrics (from report):
- Retrieval recall@3: **79.17%** (19/24)
- Supported answers: **83.33%** (20/24)
- Bilingual consistency: verified across EN and PCM prompts
- Unknown handling: abstention path tested/verified

The E2E report also records fragile/failure cases (e.g., some retrieval misses on specific prompts) for transparency.

## 21. Test Execution Instructions

Run all tests from the repository root:
```bash
PYTHONPATH=. python -m pytest
```

Run specific test modules (examples):
```bash
PYTHONPATH=. python -m pytest tests/test_retrieval.py
PYTHONPATH=. python -m pytest tests/test_generation.py
```

## 22. Privacy and Data-Handling Considerations

- The repository uses a project bursary corpus and a synthetic labelled intent dataset; no real student personal records are included.
- Queries are processed locally by the code in this repository; no external API calls are required for the baseline/tests.
- Voice STT/TTS in this repo are simulated wrappers; no audio is sent to third-party services by default.
- Do not commit secrets (`.env` is ignored) or real personal data into the corpus or logs.
- Source reuse permissions are tracked in `data/manifests/bursary_source_manifest.json`.

## 23. Known Limitations and Outstanding Work

- No baseline training notebook (`.ipynb`) is included (none exists in the current repo/original archive). Training is documented via scripts/artifacts.
- Hugging Face transformer training workflow is prepared but **not executed locally**; no HF checkpoint is included.
- TF-IDF baseline is the only trained classifier checkpoint included.
- Voice STT/TTS are simulated/offline wrappers, not production ASR/TTS integrations.
- E2E retrieval recall@3 is 79.17% (19/24), so some prompts still miss top-3 evidence.
- The technical report is intentionally excluded from the submission package pending user-authored writing.
- No deployed web UI/API is included; interaction is via Python orchestrator/scripts.

## 24. Reproducibility Instructions

From a clean environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run tests
PYTHONPATH=. python -m pytest

# Run end-to-end evaluation (regenerates data/evaluation/e2e_evaluation_report.json)
PYTHONPATH=. python app/evaluation/e2e_eval.py

# (Optional) Re-run ingestion pipeline
PYTHONPATH=. python -m app.ingestion.pipeline
```

Expected verified outcomes (this workspace):
- Pytest: `55 passed`
- E2E: `total_prompts=24`, `retrieval_recall_at_3_percentage=79.17`, `supported_answers_percentage=83.33`

## 25. Example Questions and Demonstration Workflow

### Example questions (English)
- "When is the bursary application deadline?"
- "What is the minimum CGPA requirement for bursary eligibility?"
- "Which documents do I need for bursary application?"
- "How much is the bursary application fee and is it refundable?"

### Example questions (Nigerian Pidgin)
- "Wetin be the deadline for bursary application?"
- "Wetin be di CGPA wey I need for bursary?"
- "Which documents I need for bursary application?"
- "How much be the bursary application fee and dem go refund am?"

### Demo workflow (programmatic)
```bash
PYTHONPATH=. python - <<'PY'
from app.ui.interface import CampusDeskUI

ui = CampusDeskUI()
queries = [
    "When is the bursary application deadline?",
    "Wetin be di CGPA wey I need for bursary?",
    "Which documents I need for bursary application?",
]
for q in queries:
    r = ui.process_query(q)
    g = r["generation"]
    print("---")
    print(q)
    print("Intent:", r["intent"])
    print("Lang:", g["language"])
    print("Answer:", g["response"])
    print("Citations:", g["citations"])
PY
```

For a voice-style demo (simulated), pass a transcript to `transcribe_audio(...)` or call `process_query(..., include_audio=True)` to receive TTS metadata alongside the grounded answer.
