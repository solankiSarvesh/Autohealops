from fastapi.testclient import TestClient
from app.api.main import app

client = TestClient(app)
resp = client.post("/api/chat", json={
    "message": "[Context: Analyzing incident GitHub: solankiSarvesh/autohealops-demo/app.js] what is being fixed in this code"
})
print("STATUS:", resp.status_code)
print("JSON:", resp.json())
