import requests
from qdrant_client import QdrantClient

COLLECTION_NAME = "wyrd_docs"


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
# SEARCH FUNCTION
# -----------------------------
def search(query, client, top_k=3):
    query_vector = embed_text(query)

    hits = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k
    ).points

    return hits

# -----------------------------
# GENERATE ANSWER
# -----------------------------
def generate_answer(query, context_chunks):
    context = "\n\n".join([hit.payload["text"] for hit in context_chunks])

    prompt = f"""
You are a documentation QA system.

STRICT RULES:
1. Use only exact information from the context.
2. Prefer quoting or closely paraphrasing the text.
3. Do not invent wording.
4. Maximum 4 sentences.
5. If information is missing, say: "Not found in documentation."

Context:
{context}

Question:
{query}

Answer:
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "phi3",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]


# -----------------------------
# MAIN RAG PIPELINE
# -----------------------------
def main():
    client = QdrantClient(path="qdrant_storage")

    query = input("Ask a question: ")

    hits = search(query, client)
    answer = generate_answer(query, hits)

    print("\nAnswer:\n")
    print(answer)

    print("\nSources:")
    for hit in hits:
    	print(f"- {hit.payload['source']} (score: {round(hit.score, 3)})")


if __name__ == "__main__":
    main()