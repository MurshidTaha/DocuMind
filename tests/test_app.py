import os
import tempfile

os.environ["DOCUMIND_DATA"] = tempfile.mkdtemp()
from fastapi.testclient import TestClient
import app

client = TestClient(app.app)
assert client.post("/api/auth/register", json={"email":"test@example.com","password":"test-password-123"}).status_code == 200


def test_document_lifecycle():
    response = client.post("/api/documents", files={"file": ("note.txt", b"DocuMind analyzes documents.", "text/plain")})
    assert response.status_code == 202
    assert app.process_next_job()
    doc_id = response.json()["id"]
    assert client.get("/api/documents").json()[0]["id"] == doc_id
    assert client.post("/api/documents", files={"file": ("other.txt", b"DocuMind analyzes documents.")}).status_code == 409
    assert client.delete("/api/documents/" + doc_id).status_code == 200


def test_provider_consent_required():
    response = client.post("/api/search", json={"question": "hello", "settings": {"mode": "hosted"}})
    assert response.status_code == 400


def test_retrieval_and_citation(monkeypatch):
    async def fake_embed(settings, inputs, client):
        return [[1.0, 0.0] for _ in inputs]

    async def fake_provider(settings, route, payload, client):
        return {"message": {"content": "The document concerns retrieval [1]."}}

    monkeypatch.setattr(app, "embed", fake_embed)
    monkeypatch.setattr(app, "provider_request", fake_provider)
    doc = client.post("/api/documents", files={"file": ("report.txt", b"Retrieval finds relevant passages.")}).json()
    assert app.process_next_job()
    response = client.post("/api/chat", json={"question": "retrieval", "settings": {}, "document_ids": [doc["id"]]})
    assert response.status_code == 200
    assert "[1]" in response.json()["answer"]
    assert response.json()["sources"][0]["name"] == "report.txt"


def test_accounts_are_isolated():
    doc = client.post("/api/documents", files={"file": ("private.txt", b"private content")}).json()
    other = TestClient(app.app)
    assert other.get("/api/documents").status_code == 401
    assert other.post("/api/auth/register", json={"email":"other@example.com","password":"other-password-123"}).status_code == 200
    assert other.get("/api/documents").json() == []
    assert other.delete("/api/documents/" + doc["id"]).status_code == 404
    assert other.get("/api/history").json() == []
    assert any(d["id"] == doc["id"] for d in client.get("/api/documents").json())
import json
import httpx
import pytest


@pytest.mark.parametrize("mode", ["local", "hosted"])
def test_provider_protocols_and_streaming(monkeypatch, mode):
    settings = {"mode": mode}
    if mode == "hosted":
        settings.update(api_key="test-only", hosted_consent=True, embedding_model="test-embedding")
    original = httpx.AsyncClient

    def handler(request):
        route = request.url.path
        body = json.loads(request.content)
        if route.endswith("/embed"):
            return httpx.Response(200, json={"embeddings": [[1, 0] for _ in body["input"]]})
        if route.endswith("/embeddings"):
            return httpx.Response(200, json={"data": [{"index":i,"embedding":[1,0]} for i,_ in enumerate(body["input"])]})
        if route.endswith("/api/chat"):
            return httpx.Response(200, text='{"message":{"content":"Grounded answer [1]"}}\n{"done":true}\n')
        if route.endswith("/chat/completions"):
            return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"Grounded answer [1]"}}]}\n\ndata: [DONE]\n\n')
        raise AssertionError(route)

    monkeypatch.setattr(app.httpx, "AsyncClient", lambda **kwargs: original(transport=httpx.MockTransport(handler), **kwargs))
    doc=client.post("/api/documents", files={"file": (mode+".txt", ("Protocols "+mode).encode())}).json()
    while app.process_next_job():
        pass
    response=client.post("/api/chat/stream",json={"question":"Protocols","settings":settings,"document_ids":[doc["id"]]})
    events=[json.loads(line) for line in response.text.splitlines()]
    assert events[0]["data"][0]["document_id"] == doc["id"]
    assert events[1]["data"] == "Grounded answer [1]"
    assert events[-1] == {"type":"done","data":True}
    assert client.get("/api/history").json()[0]["answer"] == "Grounded answer [1]"
    assert client.get("/api/documents/"+doc["id"]+"/passages").status_code == 200


def test_failed_document_job():
    doc=client.post("/api/documents",files={"file":("invalid.pdf",b"not a pdf")}).json()
    while app.process_next_job():
        pass
    record=next(d for d in client.get("/api/documents").json() if d["id"]==doc["id"])
    assert record["status"] == "failed"

