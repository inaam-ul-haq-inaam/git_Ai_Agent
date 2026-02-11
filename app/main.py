import os
from fastapi import FastAPI, Query
from app.ingester import ingest_github_repo
from app.vector_store import create_vector_db
from app.agent_brain import get_mistral_response # Humne abhi ye banana hai
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# Memory mein database ko temporarily store karne ke liye
repo_vault = {}

@app.get("/")
def home():
    return {"message": "GitHub AI Agent is Online!"}

@app.get("/process")
def process(url: str = Query(..., description="GitHub Repository URL")):
    try:
        # 1. Repo fetch aur metadata load karna
        docs, name = ingest_github_repo(url)
        # 2. Vector database banana
        repo_vault[name] = create_vector_db(docs, name)
        return {"status": "Success", "message": f"Repo '{name}' is now searchable."}
    except Exception as e:
        return {"status": "Error", "message": str(e)}

@app.get("/chat")
def chat(repo_name: str, question: str):
    db = repo_vault.get(repo_name)
    if not db:
        return {"error": "Repo not found. Please run /process first."}
    
    # 3. Mistral se jawab lena
    answer = get_mistral_response(db, question)
    return {"repo": repo_name, "question": question, "answer": answer}