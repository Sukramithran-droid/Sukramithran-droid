# RAG Pipeline with Hybrid Search
Retrieval stage of a RAG system: BM25 keyword search and FAISS vector search,
merged with reciprocal rank fusion. It returns source passages; answer
generation with an LLM is the next step to add.

    pip install -r requirements.txt
    python hybrid.py docs "your question"
    python evaluate.py docs questions.json
    python -m unittest

Put your `.txt` files in `docs/`.

## Results
Not measured yet.
