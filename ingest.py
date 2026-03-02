import os
import uuid
import requests
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


# -----------------------------
# CONFIG
# -----------------------------
DATA_FOLDER = "data/Wyrd Media Labs™ Company Wiki"
COLLECTION_NAME = "wyrd_docs"
VECTOR_SIZE = 768


# -----------------------------
# READ ALL MARKDOWN FILES
# -----------------------------
def load_markdown_files(folder_path):
    documents = []

    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)

                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                    documents.append({
                        "file_name": file,
                        "text": content
                    })

    return documents


# -----------------------------
# CHUNKING STRATEGY
# -----------------------------
def chunk_text(text, chunk_size=600, overlap=100):
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


# -----------------------------
# EMBEDDING FUNCTION
# -----------------------------
def embed_text(text):
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={
            "model": "nomic-embed-text",
            "prompt": text
        }
    )
    return response.json()["embedding"]


# -----------------------------
# MAIN INGESTION
# -----------------------------
def ingest():
    print("Loading markdown files...")
    docs = load_markdown_files(DATA_FOLDER)

    client = QdrantClient(path="qdrant_storage")

    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )

    all_points = []

    for doc in docs:
        chunks = chunk_text(doc["text"])

        for chunk in chunks:
            embedding = embed_text(chunk)

            all_points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "text": chunk,
                        "source": doc["file_name"]
                    },
                )
            )

    client.upsert(collection_name=COLLECTION_NAME, points=all_points)

    print(f"Ingestion complete. Stored {len(all_points)} chunks.")


if __name__ == "__main__":
    ingest()