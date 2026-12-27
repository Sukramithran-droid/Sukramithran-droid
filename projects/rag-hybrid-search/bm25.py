"""BM25 keyword ranking and reciprocal rank fusion, no dependencies."""
import math
import re
from collections import Counter


def tokenize(text):
    return re.findall(r"\w+", text.lower())


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lengths = [sum(tf.values()) for tf in self.tfs]
        self.avg = sum(self.lengths) / max(len(docs), 1) or 1
        self.df = Counter(term for tf in self.tfs for term in tf)

    def search(self, query, k=5):
        n = len(self.tfs)
        scores = {}
        for term in set(tokenize(query)):
            df = self.df.get(term)
            if not df:
                continue
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            for i, tf in enumerate(self.tfs):
                if term in tf:
                    norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg)
                    scores[i] = scores.get(i, 0) + idf * tf[term] * (self.k1 + 1) / (tf[term] + norm)
        return sorted(scores, key=scores.get, reverse=True)[:k]


def fuse(rankings, k=5, c=60):
    """Reciprocal rank fusion of several ranked lists of ids."""
    scores = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, 1):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (c + rank)
    return sorted(scores, key=scores.get, reverse=True)[:k]
