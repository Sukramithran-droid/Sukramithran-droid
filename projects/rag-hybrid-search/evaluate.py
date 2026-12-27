"""Compare recall@k: python evaluate.py docs_folder questions.json

questions.json: [{"question": "...", "source": "file.txt"}]
"""
import json
import sys

from hybrid import HybridRetriever

K = 5
retriever = HybridRetriever(sys.argv[1])
with open(sys.argv[2], encoding="utf-8") as f:
    cases = json.load(f)
methods = {
    "bm25": lambda q: retriever.bm25.search(q, K),
    "vector": lambda q: retriever.vector_search(q, K),
    "hybrid": lambda q: retriever.search(q, K),
}
for name, search in methods.items():
    hits = sum(
        any(retriever.chunks[i][0] == case["source"] for i in search(case["question"]))
        for case in cases
    )
    print(f"{name}: recall@{K} = {hits / len(cases):.2%}")
