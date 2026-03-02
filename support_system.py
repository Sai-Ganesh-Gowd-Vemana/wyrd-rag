import requests
from qdrant_client import QdrantClient
from rag import embed_text, search, generate_answer

COLLECTION_NAME = "wyrd_docs"


# -----------------------------
# CLASSIFY EMAIL
# -----------------------------
def classify_email(email_text):
    prompt = f"""
Classify the following email into ONE category:

Categories:
- Product Question
- Technical Issue
- Billing
- General Inquiry
- Spam

Return only the category name.

Email:
{email_text}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "phi3",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"].strip()

def get_best_match_score(query, client):
    query_vector = embed_text(query)

    hits = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=1
    ).points

    if not hits:
        return 0, None

    return hits[0].score, hits[0]

def process_email(email_text):
    client = QdrantClient(path="qdrant_storage")

    email_lower = email_text.lower()

    # -----------------------------
    # FAST RULE-BASED ROUTING
    # -----------------------------
    if any(word in email_lower for word in ["invoice", "billing", "payment", "refund"]):
        category = "Billing"
    elif any(word in email_lower for word in ["error", "bug", "issue", "not working", "crash"]):
        category = "Technical Issue"
    elif any(word in email_lower for word in ["price", "cost", "pricing"]):
        category = "Billing"
    else:
        # Fallback to LLM classification
        category = classify_email(email_text)

    # -----------------------------
    # RETRIEVAL CONFIDENCE CHECK
    # -----------------------------
    score, best_hit = get_best_match_score(email_text, client)

    THRESHOLD = 0.55  # Tunable threshold

    # -----------------------------
# DECISION ENGINE
# -----------------------------
    if category not in ["Billing", "Technical Issue", "Spam"] and score >= THRESHOLD:
    	answer = generate_answer(email_text, [best_hit])
    	escalation = False
    else:
    	answer = "This email requires human review."
    	escalation = True

    return {
        "category": category,
        "retrieval_score": round(score, 3),
        "escalate": escalation,
        "reply": answer
    }

if __name__ == "__main__":
    email = input("Paste email:\n\n")

    result = process_email(email)

    print("\n--- SYSTEM OUTPUT ---")
    print("Category:", result["category"])
    print("Retrieval Score:", result["retrieval_score"])
    print("Escalate:", result["escalate"])
    print("\nSuggested Reply:\n")
    print(result["reply"])
