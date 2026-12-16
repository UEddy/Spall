"""BM25 retrieval, used only as the short-context baseline.

The "10 closest letters" setup gives Savant state law, the handbook and the ten
HCD letters that BM25 ranks as most similar to the city's ADU chapter. It is the
strongest cheap alternative to loading every letter, so it is what the full
library has to beat.
"""
from __future__ import annotations

import math
import re
from collections import Counter

_STOP = set("""a an and are as at be by for from has have in is it its of on or that the
to was were will with shall may not any such this which than other per each all""".split())


def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if w not in _STOP and len(w) > 2]


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(tokens(d)) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / max(1, len(self.len))
        df = Counter()
        for t in self.tf:
            df.update(t.keys())
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def scores(self, query: str) -> list[float]:
        q = Counter(tokens(query))
        out = []
        for tf, ln in zip(self.tf, self.len):
            s = 0.0
            for w, qn in q.items():
                f = tf.get(w)
                if not f:
                    continue
                s += self.idf.get(w, 0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / self.avg))
            out.append(s)
        return out

    def top(self, query: str, k: int) -> list[int]:
        s = self.scores(query)
        return sorted(range(len(s)), key=lambda i: -s[i])[:k]
