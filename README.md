# DocuMind

A document intelligence workspace with local Ollama or hosted OpenAI inference,
hybrid search and source-linked answers.

## Run locally

From the project folder:

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000

Open http://localhost:8000. Create a workspace and upload a document.

For local mode, install Ollama, then pull llama3.2 and nomic-embed-text.
Choose models through AI Settings. For hosted mode, enter an OpenAI API key
and explicitly consent to sending documents and queries to the provider.
The key stays in browser memory for the active session.

Optional OCR: install Tesseract with the English language data.
For Docker installations, run docker compose up --build. The container includes
Tesseract and uses a persistent data volume. Docker was unavailable for local testing.

## Architecture

Browser UI -> FastAPI -> SQLite (private accounts, sessions, documents, jobs,
chunks, embedding cache and history). A persistent document ingestion queue
extracts text asynchronously and can recover pending work on restart.
Retrieval uses cosine similarity and keyword overlap. Model adapters implement
Ollama and OpenAI embedding and chat protocols. Streaming answers include
source excerpts and document passage navigation.

Current release uses SQLite and a lightweight browser interface for local
operation. The originally proposed PostgreSQL/pgvector, Redis/Celery, Next.js
and object-storage architecture remains a production scaling roadmap. Run a
single Uvicorn worker with the current queue. HTTPS, secure cookies, rate
limits and reviewed hosting configuration are required before public release.

## Tests

    python -m pip install pytest
    python -m pytest -q

API and protocol tests cover uploads, job processing, duplication, account
isolation, hosted consent, retrieval, streaming, source links and history.
They use mocked provider responses and do not require paid credentials.

Optional browser check: install Playwright and Microsoft Edge, then run
python browser_smoke.py. It starts a temporary local server.

Verification on 2026-12-26: seven backend tests passed; browser smoke test
passed. Real model inference and Tesseract OCR remain environment-dependent
and unverified. No public deployment yet.

Groq is also available as a hosted generation provider with local lexical
retrieval. A live synthetic-document test with GPT-OSS 20B returned the correct
budget and citation in 6.7 seconds. The OpenAI and Ollama adapters retain
semantic embeddings; Groq currently uses keyword retrieval. To repeat the
live test, configure GROQ_API_KEY locally and run python check_live_hosted.py.
Provider protocol reference: https://console.groq.com/docs/openai


Real OCR verification passed using an image-only PDF containing
"Document intelligence test 4821". PyMuPDF/Tesseract extracted the complete
text. The free English language data is available in runtime/tessdata locally;
start.ps1 selects it automatically. The model data is excluded from Git.

## Free deployed demo and CPU model

Live demo: https://documind.pythonanywhere.com/

The public demo runs on PythonAnywhere's free ASGI service. Use Groq or OpenAI
with your own API key. For on-device processing, run DocuMind locally and use
Ollama or select Local - CPU model.

CPU mode uses the optional local FLAN-T5 Small model. Install its dependencies
with python -m pip install -r requirements-local.txt. Place the Hugging Face
google/flan-t5-small model files in runtime/local-model (or specify the
DOCUMIND_CPU_MODEL path). The CPU option uses lexical retrieval and validates
short extractive answers against the source passage before adding citations.

Verified: seven automated tests, browser smoke test, public deployment
with real Groq streaming, and scanned PDF -> real OCR -> local CPU answer
with citation (21.11 seconds for local answer in one test).

See CASE_STUDY.md for the portfolio write-up.

![Workspace with actual local model answer](docs/workspace.png)

## Engineering case study

[Muhammad Taha’s project case study](https://tahagillani.me/projects/documind) presents the architecture, verified results and scope of this project.
