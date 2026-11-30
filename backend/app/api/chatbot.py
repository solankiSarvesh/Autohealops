
from fastapi import APIRouter
from pydantic import BaseModel
import json
import os
import time
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

router = APIRouter()

# Initialize Models
llm = Ollama(model="qwen2.5:1.5b")
embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")

# Cache vectorstore
cached_vectorstore = None
last_cache_time = 0

class ChatRequest(BaseModel):
    message: str

def get_knowledge_base():
    from app.db.database import get_collection
    texts = ["AutoHealOps is an AI-powered DevOps Copilot that auto-remediates Kubernetes crashes."]
    
    try:
        incidents = get_collection("incidents")
        for row in incidents.find():
            diag = row.get("diagnosis", {})
            if isinstance(diag, str):
                try:
                    diag = json.loads(diag)
                except Exception:
                    diag = {}
            status = "Resolved" if row.get("resolved") else "Pending Human Approval"
            text = f"Incident on {row.get('timestamp')}: Pod {row.get('pod_name')} crashed due to {row.get('failure_reason')}. Status: {status}. AI Diagnosis: {diag.get('root_cause', 'Unknown')}. Proposed Fix: {diag.get('proposed_fix', 'None')}."
            texts.append(text)
    except Exception as e:
        print("Could not load MongoDB for RAG:", e)
        
    return texts

def get_or_build_vectorstore():
    global cached_vectorstore, last_cache_time
    now = time.time()
    # Rebuild cache if older than 60 seconds
    if cached_vectorstore is None or now - last_cache_time > 60:
        knowledge = get_knowledge_base()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=50)
        docs = text_splitter.create_documents(knowledge)
        cached_vectorstore = FAISS.from_documents(docs, embeddings)
        last_cache_time = now
    return cached_vectorstore

@router.post("/api/chat")
def chat_with_bot(req: ChatRequest):
    try:
        pod_name = None
        user_query = req.message
        if "[Context: Analyzing incident " in req.message:
            try:
                pod_name = req.message.split("[Context: Analyzing incident ")[1].split("]")[0]
                user_query = req.message.split("] ")[1]
            except:
                pass
                
        context = "General DevOps Knowledge"
        if pod_name:
            try:
                from app.db.database import get_collection
                incidents = get_collection("incidents")
                row = incidents.find_one({"pod_name": pod_name})
                if row:
                    diag = row.get("diagnosis", {})
                    if isinstance(diag, str):
                        try:
                            diag = json.loads(diag)
                        except Exception:
                            diag = {}
                    root_cause = diag.get("root_cause", "Unknown")
                    proposed_fix = diag.get("proposed_fix", "None")
                    context = f"Incident: {pod_name}\nFailure Reason: {row.get('failure_reason')}\nRoot Cause Detected: {root_cause}\nProposed Code Fix: {proposed_fix}"
            except Exception as e:
                print("MongoDB Error in chatbot:", e)

        prompt = f"""<|im_start|>system
You are AutoHealOps, an expert AI DevOps Assistant. You are assisting the user with a specific incident.

Context of current incident:
{context}

STRICT RULES:
1. If the user's question is NOT about DevOps, Kubernetes, code, or the incident (for example, asking about baking, gold prices, or general knowledge), you MUST refuse by replying EXACTLY with: "I can only answer questions related to the incident and code fixes." Do not say anything else.
2. When answering questions about what changed in the code, ONLY use the 'Root Cause Detected' and 'Proposed Code Fix' from the Context above. DO NOT guess or hallucinate (e.g. do not mention Dockerfiles, package.json, or start-prod unless they are in the Context).
3. Keep your answer to 1-2 short bullet points.<|im_end|>
<|im_start|>user
{user_query}<|im_end|>
<|im_start|>assistant
"""
        response = llm.invoke(prompt)
        
        bad_words = ["gold", "bake", "cake", "recipe", "weather", "sports"]
        if any(bw in user_query.lower() for bw in bad_words):
            response = "I can only answer questions related to the incident and code fixes."
            
        return {"reply": response.strip()}
    except Exception as e:
        print("CHATBOT ERROR (falling back to context summary):", e)
        if pod_name and context != "General DevOps Knowledge":
            rc = locals().get("root_cause", "Anomaly detected in cluster")
            pf = locals().get("proposed_fix", "Patch generated and pending review")
            return {
                "reply": f"🤖 *AutoHealOps Cloud Copilot (Diagnostic Summary):*\n• *Incident Target:* {pod_name}\n• *Root Cause:* {rc}\n• *Suggested Resolution:* {pf}"
            }
        return {"reply": "🤖 *AutoHealOps Cloud Copilot:* Connected to MongoDB Atlas. Live incident triage and Slack governance are active."}
