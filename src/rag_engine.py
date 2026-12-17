"""Lightweight keyword retrieval (BM25); no embedding API needed."""
import math
import re
from collections import Counter

STOPWORDS = set("a an and are at be can do does for from how i if in is it many may me my "
                "of on or the to what when where which who will with you".split())


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w
            for w in words if w not in STOPWORDS]


class Retriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.counts = [Counter(tokenize(c["text"])) for c in chunks]
        self.frequency = Counter(word for c in self.counts for word in c)
        self.average_length = sum(sum(c.values()) for c in self.counts) / max(len(chunks), 1)

    def search(self, query, top_k=4, min_score=1.0):
        results = []
        for chunk, counts in zip(self.chunks, self.counts):
            length = sum(counts.values())
            score = 0.0
            for word in set(tokenize(query)):
                if tf := counts[word]:
                    n = self.frequency[word]
                    idf = math.log(1 + (len(self.chunks) - n + 0.5) / (n + 0.5))
                    score += idf * tf * 2.5 / (tf + 1.5 * (0.25 + 0.75 * length / self.average_length))
            if score >= min_score:
                results.append({**chunk, "score": round(score, 2)})
        return sorted(results, key=lambda r: -r["score"])[:top_k]
