import os, tempfile, json, time
os.environ["DOCUMIND_DATA"] = tempfile.mkdtemp()
from fastapi.testclient import TestClient
import app

key = os.environ["GROQ_API_KEY"]
client = TestClient(app.app)
assert client.post("/api/auth/register",json={"email":"integration@example.com","password":"integration-test-password"}).status_code == 200
doc=client.post("/api/documents",files={"file":("example.txt",b"Project Orion launched on March 12, 2024. The project budget was 42,000 dollars.")}).json()
assert app.process_next_job()
start=time.monotonic()
response=client.post("/api/chat/stream", json={"question":"What was the Project Orion budget?","document_ids":[doc["id"]],"settings":{"mode":"hosted","provider":"groq","generation_model":"openai/gpt-oss-20b","api_key":key,"hosted_consent":True}})
events=[json.loads(line) for line in response.text.splitlines()]
answer="".join(event["data"] for event in events if event["type"]=="text")
assert events[-1]["type"]=="done", events[-1]
assert "42,000" in answer or "42000" in answer, answer
assert "[1]" in answer or "\u30101\u3011" in answer, answer
print("Live hosted inference passed; latency seconds:", round(time.monotonic()-start,2))
print(answer.encode("ascii", errors="backslashreplace").decode("ascii"))

