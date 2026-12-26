import os
import tempfile
import time
from pathlib import Path
import fitz
from fastapi.testclient import TestClient

os.environ["DOCUMIND_DATA"] = tempfile.mkdtemp()
root = Path(__file__).resolve().parent
os.environ.setdefault("TESSDATA_PREFIX", str(root / "runtime" / "tessdata"))
import app

with fitz.open() as source:
    page = source.new_page()
    page.insert_text((55, 100), "Project Aurora had an approved budget of 57,000 dollars.", fontsize=17)
    image = page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
with fitz.open() as scanned:
    page = scanned.new_page()
    page.insert_image(page.rect, stream=image)
    payload = scanned.tobytes()

client = TestClient(app.app)
assert client.post("/api/auth/register", json={"email":"local-check@example.com","password":"local-check-12345"}).status_code == 200
document = client.post("/api/documents", files={"file":("scan.pdf",payload,"application/pdf")})
assert document.status_code == 202
document_id = document.json()["id"]
assert app.process_next_job()
passages = client.get(f"/api/documents/{document_id}/passages").json()["passages"]
assert any("57,000" in item["text"] for item in passages), passages
start = time.monotonic()
response = client.post("/api/chat", json={"question":"What was the approved budget?","document_ids":[document_id],"settings":{"mode":"local","provider":"cpu","generation_model":"google/flan-t5-small"}})
assert response.status_code == 200, response.text
answer = response.json()["answer"]
assert "57,000" in answer and "[1]" in answer, answer
print("Real scanned PDF to local model to cited answer passed:",answer)
print("Elapsed local answer time:",round(time.monotonic()-start,2),"seconds")
