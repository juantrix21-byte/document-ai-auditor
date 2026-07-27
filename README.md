# Document AI Auditor

A recruiter-facing document intelligence project that extracts commercial invoice data, validates arithmetic and required fields, screens unusual feature profiles, and produces an auditable JSON result.

The current MVP is deliberately honest about its scope:

- XML and JSON use structured extraction.
- Text and embedded-text PDFs use transparent pattern extraction.
- Image-only OCR is not simulated and remains a documented extension.
- All bundled documents and anomaly-reference records are synthetic.

## What reviewers can test

- switch between a valid and intentionally suspicious invoice;
- upload XML, JSON, TXT, or an embedded-text PDF;
- inspect extracted header and line-item data;
- review required-field and arithmetic controls;
- see anomaly features and a review signal;
- export the complete audit payload.

## Processing pipeline

```text
Document
   |
   v
Format-specific extraction
   |
   v
Normalized document schema
   |
   +--> Required-field controls
   +--> Line and total reconciliation
   +--> Duplicate-ready fingerprint
   +--> Isolation Forest screening
   |
   v
Auditable JSON decision package
```

An anomaly is treated as a review signal, never as proof of fraud.

## Run locally

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Or with Docker:

```bash
docker build -t document-ai-auditor .
docker run --rm -p 8501:8501 document-ai-auditor
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Repository map

- `streamlit_app.py`: public interactive demo.
- `src/extraction.py`: format-specific adapters and normalization.
- `src/validation.py`: deterministic business controls and fingerprinting.
- `src/anomaly.py`: synthetic reference population and Isolation Forest.
- `src/pipeline.py`: end-to-end audit orchestration.
- `src/samples.py`: clearly identified synthetic invoices.
- `tests/`: deterministic extraction and validation tests.
- `AGENTS.md`: technical work log.

## Current limitations

- Scanned/image-only PDFs require a real OCR adapter.
- The anomaly model is fitted to synthetic reference data.
- Duplicate detection exposes a stable fingerprint but does not yet persist a registry.
- Country-specific tax schemas should be implemented as versioned rule packs.

## Versión en español

El proyecto extrae datos de documentos comerciales, valida campos y operaciones matemáticas, genera una huella para control de duplicados y señala perfiles atípicos. La demo identifica claramente qué información es sintética y no confunde una anomalía con fraude.

