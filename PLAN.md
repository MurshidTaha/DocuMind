# DocuMind — Product and Engineering Plan

Status: planning
Owner: Taha Gillani
Project 1 of 10

## Product

An AI document intelligence workspace for students, researchers, professionals
and developers to understand, search and compare their documents.

## Features

- Document library: PDF, DOCX, TXT and Markdown.
- AI chat with streaming responses and clickable supporting source citations.
- Semantic and keyword search, reranking, document comparison and summaries.
- OCR for scanned files, saved conversations and private user workspaces.
- Background document processing, caching, rate limits and usage tracking.
- Automated retrieval and answer-quality evaluation.

## Confirmed architecture decision: user-selected AI mode

Support both local and hosted AI. Users choose their preferred mode in Settings
and may change it later. Persist the choice for each workspace or user.

### Local mode
- A locally installed model runtime (Ollama proposed) provides generation and embeddings.
- Offer model discovery, connectivity checks and clear configuration guidance.
- A self-hosted DocuMind deployment can keep its document content and model
  processing on the user's machine.
- For a remotely hosted DocuMind deployment, local inference requires a secure
  client-side integration or local companion; do not expose a local runtime
  publicly. Hosted storage must be disclosed separately from inference locality.

### Hosted mode
- Users configure a supported hosted provider and choose available models.
- Proposed OpenAI-compatible API integration first; additional providers can
  be added through adapters.
- Store user-provided credentials securely, server-side, encrypted at rest;
  never log secrets or include them in client responses.
- Clearly communicate which data is sent to the provider and potential usage costs.

### Shared behavior
- Separate generation and embedding provider interfaces.
- Explicit user consent before switching processing to a hosted provider.
- Never silently fall back from local mode to hosted inference.
- Store embedding model/version, dimensions and index configuration per document.
- Re-embed documents in the background if the selected embedding model changes;
  keep retrieval isolated from incompatible embedding spaces.
- Changing only the generation model must not require document re-indexing.
- Preserve document citations, access control and retrieval behavior across modes.
- Report provider connectivity or quota errors and allow the user to retry or
  manually choose another configured provider.

## Proposed stack

Next.js, TypeScript, Tailwind CSS; Python, FastAPI; PostgreSQL with pgvector;
Celery and Redis; PyMuPDF, python-docx and Tesseract; S3-compatible file storage;
Docker and GitHub Actions; Pytest and Playwright. Finalize implementation
details before coding.

## Screens

Dashboard, document library, AI workspace with citation viewer, search, and
settings (including local/hosted model configuration).

## Roadmap

1. Foundation, database and authentication.
2. Document ingestion, extraction and background processing.
3. Model adapters, embeddings and retrieval.
4. AI chat, streaming and citation viewer.
5. Advanced search and cross-document analysis.
6. UI refinement, tests and measured evaluation.
7. Deployment, GitHub documentation and portfolio case study.

## Completion criteria

Working demo, responsive interface, functioning document-to-answer pipeline,
traceable citations, both AI modes tested, automated tests, verified retrieval
and response metrics, documented architecture and reproducible setup.

## Pending decisions

- MVP versus later-release feature boundaries.
- Exact local and hosted model choices and supported providers.
- Deployment targets, hosting costs and availability.
- Local-client solution if remote hosting with local inference is required.
- Final visual design and implementation details.

Next: finalize MVP before beginning implementation.

## Implementation checkpoint — 2026-12-26

Status: initial working vertical slice, development preview.

Implemented FastAPI, SQLite and a lightweight browser UI as an incremental
foundation. SQLite and plain HTML/JS reduce setup dependencies for this first
slice; the proposed production architecture remains a future migration.
PDF/DOCX/TXT/Markdown extraction, chunking, duplicate detection, local Ollama and
hosted OpenAI provider adapters, explicit hosted consent, per-model embedding
cache, hybrid retrieval and source-grounded chat are implemented. API keys are
held in session memory in the development browser, not persisted. The preview
is single-user and must be run on localhost.

Verification: three pytest tests passed (document lifecycle, missing hosted
consent, and mocked retrieval/citations). Real inference remains unverified:
Ollama is not installed on PATH and hosted credentials have not been configured.

Next: test both providers end to end, build private user workspaces and secure
credential storage, add streaming, OCR, searchable chat history, asynchronous
processing, citation navigation, and production deployment. Evaluate model
retrieval accuracy. See README.md for the local startup command.

## Second implementation checkpoint

Implemented scrypt password hashing, HTTP-only session cookies, registration,
login/logout, private account document and conversation isolation, persisted
chat history, optional PDF OCR integration, and streaming chat responses in
the browser. Tests: four passed, including private account isolation.
Hosted OpenAI and local Ollama real inference remain unverified. GitHub CLI
authentication is invalid. Deployment access is not configured.
Remaining: real provider validation, OCR validation with installed language
data, durable document jobs, production architecture, browser and integration
coverage, and public release.

## Local release checkpoint

Added persistent SQLite ingestion jobs, polling status, failed-document
reporting, source passage navigation, Docker/Compose configuration with
Tesseract, CI workflow, and launch script. Seven automated tests passed,
including both mocked provider streaming protocols, plus an actual Edge
browser smoke test covering signup, upload, ingestion, settings and logout.

Local MVP is runnable. Outstanding external dependencies: real local Ollama
models and actual hosted API credentials, Tesseract OCR execution, Docker build,
GitHub authentication/public repository, and public hosting. Production
scaling architecture and remaining planned features (advanced analytics,
provider rate limiting, full original-file viewer, evaluation with real
embeddings) remain outstanding. Do not represent this as a production release.

## Publication checkpoint

Repository: https://github.com/MurshidTaha/DocuMind
GitHub Actions offline test workflow passed on main (run 51932944123).
Groq hosted provider added through its OpenAI-compatible endpoint, with
local lexical retrieval. Real synthetic-document answer returned the correct
budget and citation in 6.7 seconds. Ollama/OpenAI semantic modes remain
available. Actual Ollama/OCR checks and deployment are pending runtime
installation and Hugging Face authentication.

## Verified free deployment and local AI checkpoint

- Public demo: https://documind.pythonanywhere.com/
- Created PythonAnywhere Beginner ASGI service; fixed absolute executable
  path and configured HTTP(S) proxy provided by the free host.
- Public HTTPS, signup, queued upload, real Groq streaming, correct answer
  and citation passed an end-to-end synthetic document test.
- Downloaded FLAN-T5 Small weights and tokenizer files into local ignored
  runtime/local-model. Added CPU local inference adapter and settings option.
- Real scanned PDF -> OCR -> local model -> correct cited answer passed;
  observed local response time 21.11 seconds.
- Seven offline tests passed. CASE_STUDY.md added.
- Ollama and OpenAI real endpoints are not independently verified;
  their adapters pass simulated protocol tests.
- Public MVP is a free portfolio demo. Production scaling and advanced
  originally planned features remain a future roadmap.
