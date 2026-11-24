import os
import json
import math
import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
EMBEDDING_MODEL = "nomic-embed-text"

def get_embedding(text):
    url = f"{OLLAMA_URL}/api/embeddings"
    payload = {"model": EMBEDDING_MODEL, "prompt": text}
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json().get("embedding", [])
    except Exception as e:
        print(f"Error getting embedding: {e}")
        return []

def cosine_similarity(vec1, vec2):
    if not vec1 or not vec2:
        return 0.0
    dot = sum(a*b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a*a for a in vec1))
    mag2 = math.sqrt(sum(b*b for b in vec2))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)

class PurePythonVectorStore:
    def __init__(self, db_path="vector_db.json"):
        self.db_path = db_path
        self.documents = []
        self.load()
        
    def load(self):
        if os.path.exists(self.db_path):
            with open(self.db_path, 'r') as f:
                self.documents = json.load(f)
                
    def save(self):
        with open(self.db_path, 'w') as f:
            json.dump(self.documents, f)
            
    def add_document(self, doc_id, text, metadata=None):
        embedding = get_embedding(text)
        if not embedding:
            print(f"Skipping {doc_id} due to missing embedding.")
            return
            
        self.documents.append({
            "id": doc_id,
            "text": text,
            "metadata": metadata or {},
            "embedding": embedding
        })
        self.save()
        
    def search(self, query, top_k=3):
        query_embedding = get_embedding(query)
        if not query_embedding:
            return []
            
        results = []
        for doc in self.documents:
            sim = cosine_similarity(query_embedding, doc["embedding"])
            results.append({"doc": doc, "similarity": sim})
            
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]

if __name__ == "__main__":
    print("Testing Vector DB...")
    db = PurePythonVectorStore("test_db.json")
    
    print("Adding documents...")
    db.add_document("doc1", "The application runs on port 8000.", {"type": "code"})
    db.add_document("doc2", "Kubernetes uses port 8080 by default.", {"type": "config"})
    db.add_document("doc3", "To fix a CrashLoopBackOff, check the logs.", {"type": "remediation"})
    
    print("Searching for: 'port mismatch'")
    results = db.search("port mismatch", top_k=2)
    for r in results:
        print(f"Score: {r['similarity']:.4f} | Text: {r['doc']['text']}")
        
    # Cleanup
    if os.path.exists("test_db.json"):
        os.remove("test_db.json")
