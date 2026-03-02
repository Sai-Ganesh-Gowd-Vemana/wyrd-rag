\# Wyrd Local RAG + Support Automation



A fully local Retrieval-Augmented Generation (RAG) system built over the Wyrd Company Wiki with a hybrid support inbox routing layer.



\## Stack

\- LLM: phi3 (Ollama)

\- Embeddings: nomic-embed-text

\- Vector Store: Qdrant (local persistent)

\- No external API usage per query



\## Features

\- Recursive Markdown ingestion

\- Sliding window chunking

\- Source-aware retrieval

\- Similarity score gating

\- Hybrid rule-based + LLM classification

\- Escalation logic for non-product queries



\## Setup



1\. Pull models:

&nbsp;  ollama pull phi3

&nbsp;  ollama pull nomic-embed-text



2\. Install dependencies:

&nbsp;  pip install -r requirements.txt



3\. Ingest documents:

&nbsp;  python ingest.py



4\. Run system:

&nbsp;  python support\_system.py

