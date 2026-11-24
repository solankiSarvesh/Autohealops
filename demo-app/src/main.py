from fastapi import FastAPI
import os

app = FastAPI(title="Demo App for AutoHealOps")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "demo-app"}

@app.get("/")
def read_root():
    port = os.getenv("PORT", "8000")
    return {"message": "Hello from the Demo App!", "configured_port": port}
