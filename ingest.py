import os
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer


# -------------------------
# LOAD ENV
# -------------------------
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# -------------------------
# CLIENTS
# -------------------------
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
openai = OpenAI(api_key=OPENAI_API_KEY)

# -------------------------
# CHUNKER
# -------------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

# -------------------------
# EMBEDDING FUNCTION
# -------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")
def get_embedding(text):
    return model.encode(text).tolist()

# -------------------------
# STEP 1: GET DOCUMENTS
# -------------------------
docs = supabase.table("knowledge_documents").select("*").execute().data

print(f"Found {len(docs)} documents")

# -------------------------
# PROCESS EACH DOCUMENT
# -------------------------
for doc in docs:

    file_path = doc["storage_path"]
    document_id = doc["id"]

    print("\nProcessing:", file_path)

    # -------------------------
    # STEP 2: DOWNLOAD FILE
    # -------------------------
    file_bytes = supabase.storage.from_("hr-documents").download(file_path)
    text = file_bytes.decode("utf-8")

    # -------------------------
    # STEP 3: CHUNK TEXT
    # -------------------------
    chunks = splitter.split_text(text)

    print(f"Chunks: {len(chunks)}")

    # -------------------------
    # STEP 4: EMBEDD + INSERT
    # -------------------------
    for i, chunk in enumerate(chunks):

        embedding = get_embedding(chunk)

        supabase.table("document_chunks").insert({
            "document_id": document_id,
            "chunk_text": chunk,
            "chunk_index": i,
            "embedding": embedding
        }).execute()

    print("Inserted:", file_path)

print("\nDONE 🚀 All documents ingested")