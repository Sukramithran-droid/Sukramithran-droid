"""Hybrid retrieval: BM25 + FAISS vector search.

Usage: python hybrid.py docs_folder "your question"
"""
import sys
from pathlib import Path

import faiss
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

from bm25 import BM25, fuse


class HybridRetriever:
    def __init__(self, folder):
        splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
        self.chunks = []  # (file name, text)
        for path in sorted(Path(folder).glob("*.txt")):
            for piece in splitter.split_text(path.read_text(encoding="utf-8")):
                self.chunks.append((path.name, piece))
        if not self.chunks:
            raise ValueError(f"No text found in .txt files in {folder}")
        texts = [text for _, text in self.chunks]
        self.bm25 = BM25(texts)
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        vectors = self.model.encode(texts, normalize_embeddings=True)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def vector_search(self, query, k):
        vector = self.model.encode([query], normalize_embeddings=True)
        _, ids = self.index.search(vector, min(k, len(self.chunks)))
        return ids[0].tolist()

    def search(self, query, k=5):
        return fuse([self.bm25.search(query, 20), self.vector_search(query, 20)], k)


if __name__ == "__main__":
    retriever = HybridRetriever(sys.argv[1])
    for i in retriever.search(sys.argv[2]):
        name, text = retriever.chunks[i]
        print(f"[{name}] {text}\n")
