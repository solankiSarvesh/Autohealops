from fastapi.testclient import TestClient
from app.api.main import app
from app.db.database import get_collection

incidents = get_collection("incidents")
print("AVAILABLE PODS:", [doc.get("pod_name") for doc in incidents.find()])

client = TestClient(app)
resp = client.post("/api/chat", json={
    "message": "[Context: Analyzing incident GitHub: solankiSarvesh/autohealops-demo/app.js] what is being fixed in this code"
})
print("STATUS:", resp.status_code)
print("JSON:", resp.json())
