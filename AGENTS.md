# AGENTS.md

## Purpose

Technical work log for Document AI Auditor. `README.md` is the public product narrative; this file records implementation decisions, validations, and engineering debt.

## Technical principles

- Never label deterministic parsing as generative AI.
- Never claim OCR support when only embedded PDF text is processed.
- Anomaly scores are review signals, not fraud determinations.
- Monetary validation must remain deterministic and independently testable.
- Uploaded document bytes must not be persisted by the demo.
- Synthetic and real evidence must be clearly separated.

## Current architecture

- Python 3.12 target runtime.
- Streamlit public interface.
- XML, JSON, TXT, and embedded-text PDF adapters.
- Canonical normalized invoice dictionary.
- Deterministic arithmetic and required-field rules.
- SHA-256-derived document fingerprint.
- Scikit-learn Isolation Forest against a synthetic reference population.
- Docker and built-in `unittest`.

## Technical log

### 2026-07-27 — Initial executable MVP

#### Implemented

- Created an independent, deployment-ready project structure.
- Added a structured XML invoice adapter with line extraction.
- Added JSON, text-pattern, and embedded-text PDF adapters.
- Added required-field, line arithmetic, subtotal, tax, and payable-total controls.
- Added a deterministic document fingerprint suitable for a future duplicate registry.
- Added anomaly feature engineering and Isolation Forest screening.
- Added valid and deliberately inconsistent synthetic sample invoices.
- Added an interactive Streamlit audit interface and JSON download.
- Added deterministic unit tests, Dockerfile, and requirements manifest.

#### Decisions

- OCR is explicitly deferred until a real engine and measurable document test set are included.
- The first normalized schema is invoice-focused to keep validation meaningful.
- Rules and anomaly screening remain separate so probabilistic output cannot override arithmetic evidence.
- Uploaded files are processed in memory and are not written to disk.

#### Validation status

- Static implementation completed.
- Unit tests executed successfully: 4/4 passing.
- Streamlit 1.60 smoke test executed successfully with no application exceptions.
- Docker build validation remains pending because Docker Desktop's Linux daemon was not running during the shared validation pass.

#### Pending

- Run the prepared GitHub Actions workflow after the repository is published.
- Add an image OCR adapter with confidence per field.
- Start Docker Desktop and validate the image build.
- Add a persistent duplicate registry for demo sessions.
- Define versioned Peruvian electronic-document rule packs.
- Add annotated document fixtures and extraction-quality metrics.
- Deploy the public demo and record its stable URL.

### 2026-07-27 — GitHub publication

#### Completed

- Published the repository publicly at `https://github.com/juantrix21-byte/document-ai-auditor`.
- Confirmed local and remote `main` point to commit `be1a227`.
- Confirmed the local working tree is clean after publication.
- Confirmed the initial GitHub Actions workflow completed successfully.

#### Remaining publication work

- Deploy the Streamlit application and record the stable demo URL.
- Add repository topics, social preview, and demo URL metadata.
- Link the live demo and source repository from the main portfolio.
