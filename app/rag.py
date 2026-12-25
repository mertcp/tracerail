"""Optional scan of the work-note archive with local TF-IDF.

Set TRACERAIL_RAG=0 to skip the scan. Retrieval stays on this machine;
no embedding API is called.
"""

from __future__ import annotations

import math
import os
import re
from collections import Counter

from app.archive import NOTES
from app.scoring import SIGNALS

TOKEN = re.compile(r"[a-z0-9]+")


def rag_enabled():
    return os.environ.get("TRACERAIL_RAG", "1") != "0"


def _tokens(text):
    return TOKEN.findall(text.lower())


def _idf(docs):
    df = Counter()
    for tokens in docs:
        df.update(set(tokens))
    n = len(docs)
    return {term: math.log((1 + n) / (1 + count)) + 1.0 for term, count in df.items()}


def _vector(tokens, idf):
    counts = Counter(tokens)
    length = float(len(tokens) or 1)
    return {term: (count / length) * idf.get(term, 0.0) for term, count in counts.items()}


def _cosine(left, right):
    dot = sum(weight * right.get(term, 0.0) for term, weight in left.items())
    left_norm = math.sqrt(sum(weight * weight for weight in left.values()))
    right_norm = math.sqrt(sum(weight * weight for weight in right.values()))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return dot / (left_norm * right_norm)


NOTE_TOKENS = [_tokens("{0} {1}".format(note["system"], note["text"])) for note in NOTES]
IDF = _idf(NOTE_TOKENS + [["doors", "brakes", "hvac", "traction"]])
NOTE_VECTORS = [_vector(tokens, IDF) for tokens in NOTE_TOKENS]


def query_text(component):
    system = component.system
    parts = [system.kind, component.name, component.state.replace("_", " ")]
    latest = {}
    for reading in sorted(component.readings, key=lambda item: item.recorded_at):
        latest[reading.metric] = reading.value
    for metric, _normal, _limit, _higher in SIGNALS[system.kind]:
        if metric in latest:
            parts.append(metric.replace("_", " "))
            parts.append(str(latest[metric]))
    for event in sorted(component.events, key=lambda item: item.occurred_at)[-3:]:
        parts.append(event.summary)
    return " ".join(parts)


def retrieve(component, limit=3):
    """Return the closest archive notes for this asset, or [] when the scan is off."""
    if not rag_enabled():
        return []
    query = _vector(_tokens(query_text(component)), IDF)
    ranked = []
    for note, vector in zip(NOTES, NOTE_VECTORS):
        if note["system"] != component.system.kind:
            continue
        score = _cosine(query, vector)
        text = note["text"].lower()
        if component.state != "healthy" and "inside normal" in text:
            score *= 0.2
        if score > 0.0:
            ranked.append((score, note))
    ranked.sort(key=lambda item: item[0], reverse=True)
    hits = []
    for score, note in ranked[:limit]:
        hits.append({
            "id": note["id"],
            "system": note["system"],
            "train": note["train"],
            "car": note["car"],
            "text": note["text"],
            "score": round(score, 3),
        })
    return hits
