# DocuMind — Portfolio case study

## Overview

A document intelligence application that combines private document
workspaces, asynchronous ingestion, passage retrieval, and AI answers
with source citations.

Repository: https://github.com/MurshidTaha/DocuMind
Live demo: https://documind.pythonanywhere.com/

## Problem

Finding and synthesizing relevant information across technical and research
documents takes time. Users also need to know which source supports an answer
and whether their documents are processed locally or by a hosted provider.

## Solution

DocuMind offers document upload and OCR, private workspaces, source search,
cited chat, and saved conversation history. Users can select local Ollama or
CPU model inference on a self-hosted installation, or hosted Groq/OpenAI
inference. Hosted processing requires explicit consent and a user-provided
token.

## Architecture

Browser interface -> FastAPI API -> SQLite document/job/session database ->
document extraction and passage chunks -> provider-specific retrieval ->
AI response and source viewer.

The persistent ingestion queue decouples upload from extraction. Embedding
caches are isolated by model/provider. Hosted Groq and the local FLAN-T5 model
use local keyword ranking; OpenAI and Ollama support hybrid vector/keyword
retrieval. Hosted output streams to the browser; FLAN-T5 produces short
extractive answers verified against a retrieved passage.

## Engineering decisions

- A simple single-process worker and SQLite provide a reproducible free
  deployment without external infrastructure. Distributed queues and a vector
  database remain an explicit scaling path.
- Passwords use salted scrypt hashing and authenticated sessions use HTTP-only
  cookies. Documents, jobs, and conversation history are scoped to the account.
- Source excerpts and page references are returned alongside answers.
- The local CPU model makes inference possible without an API key or GPU.
- Public hosting uses the free PythonAnywhere ASGI service and its outbound
  proxy, with secure cookies.

## Verified outcomes (December 26, 2026)

- Automated backend tests passed, covering account isolation, ingestion,
  duplicate detection, hosted consent and mocked provider streaming.
- Browser smoke test passed for account creation, upload, processing, model
  settings and logout.
- Real local OCR extracted text from an image-only PDF.
- Real hosted Groq inference passed on the public deployment, including upload,
  source retrieval, streamed answer and citation.
- Real local FLAN-T5 CPU inference returned the expected cited budget.

## Limitations and future development

The public demo requires users to supply their own hosted AI credentials.
Local generation runs on a machine where the model/runtime is installed.
The local CPU model is an extractive question-answering fallback, and
Ollama/OpenAI live API verification remains outstanding. PythonAnywhere's
free service is limited and requires periodic renewal. Higher-scale
retrieval, durable distributed jobs, broader evaluation, and richer
document analysis remain future improvements.

## Product screenshot

![DocuMind real local AI answer and linked source](docs/workspace.png)

Captured from the actual application using the CPU model with a synthetic
test document. The answer, citation, source excerpt and history were
produced by the running application.
