"""Related notes by rare shared words. Common words are down-weighted."""

import math
from collections import defaultdict

from quillfold.rank import tokens


def document_frequency(chunks):
    counts = defaultdict(int)
    for chunk in chunks:
        for tok in set(tokens("%s %s" % (chunk.get("heading") or "", chunk.get("body") or ""))):
            counts[tok] += 1
    return counts


def weight_table(chunks):
    counts = document_frequency(chunks)
    total = float(len(chunks) or 1)
    return {tok: math.log((total + 1.0) / (count + 1.0)) + 1.0 for tok, count in counts.items()}


def _weighted(text, weights):
    score = defaultdict(float)
    for tok in tokens(text):
        score[tok] += weights.get(tok, 1.0)
    return score


def related(chunk, chunks, k=3):
    weights = weight_table(chunks)
    mine = _weighted("%s %s" % (chunk.get("heading") or "", chunk.get("body") or ""), weights)
    if not mine:
        return []
    ranked = []
    for other in chunks:
        if other.get("id") == chunk.get("id"):
            continue
        theirs = _weighted("%s %s" % (other.get("heading") or "", other.get("body") or ""), weights)
        if not theirs:
            continue
        shared = set(mine) & set(theirs)
        if not shared:
            continue
        score = sum(min(mine[tok], theirs[tok]) for tok in shared)
        hit = dict(other)
        hit["related"] = round(score, 3)
        ranked.append(hit)
    ranked.sort(key=lambda item: item["related"], reverse=True)
    return ranked[:k]


def see_also(chunks, k=2):
    """One related link per source, so the report is not six copies of the same note."""
    links = []
    seen_sources = set()
    for chunk in chunks:
        if chunk.get("source") in seen_sources:
            continue
        hits = [hit for hit in related(chunk, chunks, k=k) if hit.get("source") != chunk.get("source")]
        if not hits:
            continue
        seen_sources.add(chunk["source"])
        links.append(
            {
                "source": chunk["source"],
                "heading": chunk.get("heading"),
                "also": {"source": hits[0]["source"], "heading": hits[0].get("heading"), "score": hits[0]["related"]},
            }
        )
    return links
