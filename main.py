import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from supabase import create_client
from sentence_transformers import SentenceTransformer
from groq import Groq

# -------------------------
# LOAD ENV
# -------------------------
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# -------------------------
# INIT CLIENTS
# -------------------------
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

groq_client = Groq(api_key=GROQ_API_KEY)

# -------------------------
# FASTAPI APP
# -------------------------
app = FastAPI(title="HR Copilot API")

# -------------------------
# REQUEST MODEL
# -------------------------
class ChatRequest(BaseModel):
    query: str


# -------------------------
# EMBEDDING FUNCTION
# -------------------------
def get_embedding(text: str):
    return embedding_model.encode(text).tolist()


# -------------------------
# VECTOR SEARCH FUNCTION
# -------------------------
def search_chunks(query_embedding, top_k=5):

    response = supabase.rpc(
        "match_document_chunks",
        {
            "query_embedding": query_embedding,
            "match_count": top_k
        }
    ).execute()

    return response.data


# -------------------------
# GROQ LLM RESPONSE
# -------------------------
def generate_answer(query, context_chunks):

    context_text = "\n\n".join(
        [chunk["chunk_text"] for chunk in context_chunks]
    )

    prompt = f"""
You are an AI HR Copilot assistant.

Use the context below to answer the user's question.
If the answer is not in context, say "I don't have enough information."

CONTEXT:
{context_text}

QUESTION:
{query}

Answer clearly and professionally:
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


# -------------------------
# MAIN CHAT ENDPOINT
# -------------------------
@app.post("/chat")
def chat(request: ChatRequest):

    query = request.query

    # 1. Embed query
    query_embedding = get_embedding(query)

    # 2. Search in Supabase pgvector
    chunks = search_chunks(query_embedding)

    if not chunks:
        return {
            "answer": "I couldn't find relevant HR information.",
            "sources": []
        }

    # 3. Generate LLM response
    answer = generate_answer(query, chunks)

    return {
        "answer": answer,
        "sources": [
            {
                "text": c["chunk_text"][:200],
                "document_id": c["document_id"]
            }
            for c in chunks
        ]
    }


# -------------------------
# RUN APP
# -------------------------
# uvicorn main:app --reload