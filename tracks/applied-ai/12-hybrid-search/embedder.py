"""A stand-in for a real embedding model, so the retrieval exercises run offline, free and deterministically.

Read-only: provided by the exercise. In production you'd call an embedding API instead (Voyage AI, OpenAI,
Cohere) or run a local model (sentence-transformers); anything that satisfies `Embedder` plugs in.

HashingEmbedder uses *feature hashing*: every word and every character trigram of a text is hashed into one
of `dim` buckets (with a +/-1 sign from the hash). Each feature adds sqrt(its count), so a word repeated
10 times doesn't drown out the rest, and the vector is L2-normalized.
Texts that share words and word pieces ("refund", "refunds", "refunded") land close together. It knows
nothing about meaning: "cancel" and "terminate" share no trigrams, so it can't match them. A real model can.
"""
import hashlib
import math
import re
from collections import Counter
from typing import Protocol

Vector = list[float]


class Embedder(Protocol):
    dim: int

    def embed(self, texts: list[str]) -> list[Vector]:
        """One unit-length vector per text, all of length `dim`."""
        ...


_WORD = re.compile(r"[a-z0-9]+")


class HashingEmbedder:
    def __init__(self, dim: int = 1024):
        self.dim = dim

    def _features(self, text: str) -> list[str]:
        words = _WORD.findall(text.lower())
        feats = [f"w:{w}" for w in words]
        for w in words:
            padded = f"<{w}>"
            feats += [f"c:{padded[i:i + 3]}" for i in range(len(padded) - 2)]
        return feats

    def embed(self, texts: list[str]) -> list[Vector]:
        out = []
        for text in texts:
            v = [0.0] * self.dim
            for f, count in Counter(self._features(text)).items():
                h = int.from_bytes(hashlib.blake2b(f.encode(), digest_size=8).digest(), "big")  # stable, unlike hash()
                v[h % self.dim] += math.sqrt(count) if (h >> 32) & 1 else -math.sqrt(count)
            norm = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / norm for x in v])
        return out
