**This repository contains a local RAG + support automation system.**

Before describing the implementation, here is the reasoning behind key design decisions.

## Technical Reflection

### Why I Chunked the Way I Did

I used sliding window chunking instead of fixed disjoint blocks to preserve semantic continuity across sections.

The Wyrd wiki content contains short conceptual pages; hard splits would lose contextual flow.

Overlapping windows reduce the chance of cutting key definitions in half.

Smaller chunks improve embedding specificity, but too small increases fragmentation — I balanced for retrieval precision over raw coverage.

The goal was retrieval stability, not just token fitting.

If I had more time, I would:
- Experiment with semantic-aware chunking instead of character/window-based splitting.
- Compare retrieval quality using evaluation prompts.
- Tune chunk size dynamically based on section density.


### Why I Added Similarity Gating

Most RAG demos blindly pass top-k results to the model.

That leads to hallucinated confidence when the corpus doesn’t contain the answer.

I introduced a similarity threshold to block weak matches.

If the score is low, the system escalates instead of fabricating.

This makes the system behave more like an internal knowledge tool and less like a creative assistant.

Where it could break:
- Threshold is static.
- Different queries have different natural similarity ranges.
- A better approach would use percentile-based adaptive gating.


### Why Hybrid Classification Instead of Pure LLM

Pure LLM classification is expensive and unstable for obvious patterns.

Simple rule checks (e.g., "invoice", "error") handle deterministic cases instantly.

LLM fallback handles ambiguity.

Retrieval score acts as a second confidence layer before auto-reply.

This reduces unnecessary LLM usage and gives clearer escalation boundaries.

Improvements:
- Replace keyword checks with intent embeddings.
- Add confidence scoring from the classifier itself.


### Where It Breaks

- No evaluation harness for retrieval accuracy.
- Static chunk size and threshold.
- No conversation memory.
- No rate limiting or concurrency handling.
- No monitoring/logging layer.
- If corpus grows significantly, performance tuning will be required.
- Email classifier is logic + LLM heuristic, not trained.


### What I Would Improve Next

- Add retrieval evaluation metrics.
- Implement adaptive chunking.
- Replace rule-based classification with embedding clustering.
- Add logging and query tracing.
- Convert to FastAPI service instead of CLI.
- Add test cases for escalation boundaries.


### What This Project Proves

- I understand RAG beyond surface implementation.
- I understand chunking trade-offs.
- I understand hallucination mitigation strategies.
- I understand confidence-based automation.
- I structured a pipeline instead of assembling libraries.

## System Overview

The system has two core layers:

1. **Knowledge Retrieval (RAG Engine)**  
   Ingests company documentation, creates embeddings, stores vectors, and generates grounded responses using similarity-based retrieval.

2. **Support Email Routing Layer**  
   Classifies incoming emails, checks retrieval confidence, and decides whether to auto-reply or escalate to human review.

This is not just a chatbot. It is a retrieval + decision pipeline.

---

## Tech Stack

- **LLM Runtime:** phi3 (via Ollama)
- **Embedding Model:** nomic-embed-text
- **Vector Database:** Qdrant (local persistent storage)
- **Language:** Python
- **Architecture:** Fully local, no external API calls per query

All components run locally to simulate an internal deployment environment.

---

## Key Features

- Recursive Markdown ingestion
- Sliding window chunking with overlap
- Persistent vector storage
- Source-aware retrieval
- Similarity score gating
- Hybrid rule-based + LLM classification
- Confidence-based escalation logic

---

## Project Structure

- `ingest.py` → Parses Markdown files and builds embeddings
- `rag.py` → Handles retrieval and answer generation
- `support_system.py` → Email classification and escalation logic
- `data/` → Exported Wyrd Company Wiki (Markdown)
- `qdrant_storage/` → Local vector database storage

---

## Requirements

- Python 3.9+
- Ollama installed locally
- Models pulled:
  - `phi3`
  - `nomic-embed-text`

---

## Setup & Run

### 1. Pull Required Models

```bash
ollama pull phi3
ollama pull nomic-embed-text
```

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Ingest Documentation

```bash
python ingest.py
```

This step parses the Markdown files, generates embeddings, and stores vectors in Qdrant.

---

### 4. Run Support System

```bash
python support_system.py
```

You can test:

- Direct RAG-style queries  
- Support-style email inputs (auto-reply vs escalation)
