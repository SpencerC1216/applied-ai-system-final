"""A small retrieval step over the hand-written knowledge base (data/knowledge_base.json).

Two jobs:
1. `related_labels` - which genres/moods are neighbors of the user's pick, so the scorer can give
   partial credit instead of treating "sad" and "moody" as unrelated.
2. `retrieve` - find the knowledge-base entries most relevant to a text query (TF-IDF cosine
   similarity, no external libraries), so the explainer can quote facts instead of guessing.
"""
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List

STOP = {"a", "an", "and", "the", "of", "to", "in", "with", "for", "or", "that", "is", "it", "on", "as", "by", "often"}


@dataclass
class Doc:
    kind: str          # "genre" or "mood"
    name: str
    text: str          # description, used as the quotable fact
    related: List[str]


def load_kb(path: str = "data/knowledge_base.json") -> List[Doc]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    docs = []
    for kind_plural, kind in (("genres", "genre"), ("moods", "mood")):
        for name, entry in raw[kind_plural].items():
            docs.append(Doc(kind, name, entry["description"], entry["related"]))
    return docs


def _tokens(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-z0-9&]+", text.lower()) if w not in STOP]


def _vector(tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
    counts = Counter(tokens)
    return {w: c * idf.get(w, 0.0) for w, c in counts.items()}


def _cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
    dot = sum(v * b.get(w, 0.0) for w, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def retrieve(query: str, docs: List[Doc], k: int = 3) -> List[Doc]:
    """Return the k knowledge-base entries most similar to `query` (empty if nothing overlaps)."""
    doc_tokens = [_tokens(f"{d.name} {d.text}") for d in docs]
    n = len(docs)
    df = Counter(w for toks in doc_tokens for w in set(toks))
    idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}
    q = _vector(_tokens(query), idf)
    scored = [(_cosine(q, _vector(toks, idf)), d) for toks, d in zip(doc_tokens, docs)]
    scored = [(s, d) for s, d in scored if s > 0]
    scored.sort(key=lambda x: -x[0])
    return [d for _, d in scored[:k]]


def lookup(kind: str, name: str, docs: List[Doc]) -> Doc | None:
    """Exact entry for a genre or mood, or None if the knowledge base has no entry for it."""
    for d in docs:
        if d.kind == kind and d.name == name.lower():
            return d
    return None


def related_labels(prefs: Dict, docs: List[Doc]) -> Dict[str, List[str]]:
    """Neighbor genres and moods for the user's favorites (empty lists if unknown)."""
    g = lookup("genre", str(prefs.get("favorite_genre", "")), docs)
    m = lookup("mood", str(prefs.get("favorite_mood", "")), docs)
    return {"related_genres": g.related if g else [], "related_moods": m.related if m else []}
