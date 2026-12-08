"""Local index experiments that sit beside the lexical ranker.

Hashing vectors are not a model download. They are a stand-in I can
swap later. Hybrid search mixes them with the token overlap score.
"""

import hashlib
import math
import re
from collections import defaultdict

from quillfold.rank import rank, tokens

WORD = re.compile(r"[a-z0-9']+")
DIM = 256


def embed(text, dim=DIM):
    vec = [0.0] * dim
    toks = WORD.findall((text or "").lower())
    if not toks:
        return vec
    for tok in toks:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:2], "big") % dim
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vec[bucket] += sign
    for left, right in zip(toks, toks[1:]):
        digest = hashlib.sha256(("%s_%s" % (left, right)).encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:2], "big") % dim
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vec[bucket] += 0.5 * sign
    norm = math.sqrt(sum(value * value for value in vec)) or 1.0
    return [value / norm for value in vec]


def cosine(left, right):
    return sum(a * b for a, b in zip(left, right))


def vector_search(query, chunks, k=4):
    qvec = embed(query)
    if not any(qvec):
        return []
    scored = []
    for chunk in chunks:
        text = "%s\n%s" % (chunk.get("heading", ""), chunk.get("body", ""))
        score = cosine(qvec, embed(text))
        if score <= 0:
            continue
        hit = dict(chunk)
        hit["vector"] = round(score, 4)
        scored.append(hit)
    scored.sort(key=lambda item: item["vector"], reverse=True)
    return scored[:k]


def hybrid_search(query, chunks, k=4, lexical_weight=0.55):
    """Mix overlap rank with hashing vectors. Weights are the knob I keep retuning."""
    lexical = rank(query, chunks, k=max(k * 3, k))
    vectors = vector_search(query, chunks, k=max(k * 3, k))
    by_id = {}
    for hit in lexical:
        row = dict(hit)
        row["lexical"] = float(hit.get("score") or 0)
        row["vector"] = 0.0
        by_id[hit["id"]] = row
    for hit in vectors:
        row = by_id.get(hit["id"])
        if row is None:
            row = dict(hit)
            row["lexical"] = 0.0
            by_id[hit["id"]] = row
        row["vector"] = float(hit.get("vector") or 0)
    fused = []
    for row in by_id.values():
        if row["lexical"] == 0 and row["vector"] <= 0:
            continue
        combined = (lexical_weight * row["lexical"]) + ((1.0 - lexical_weight) * row["vector"])
        row["score"] = round(combined, 4)
        row["mode"] = "hybrid"
        fused.append(row)
    fused.sort(key=lambda item: item["score"], reverse=True)
    return fused[:k]


def build_synonyms(chunks, min_together=2, top=4):
    """Words that share a heading often enough become a tiny expansion list."""
    together = defaultdict(lambda: defaultdict(int))
    for chunk in chunks:
        seen = sorted(set(tokens("%s %s" % (chunk.get("heading", ""), chunk.get("body", "")))))
        for i, left in enumerate(seen):
            for right in seen[i + 1 : i + 8]:
                together[left][right] += 1
                together[right][left] += 1
    table = {}
    for word, pals in together.items():
        ranked = [(count, other) for other, count in pals.items() if count >= min_together]
        ranked.sort(reverse=True)
        if ranked:
            table[word] = [other for _count, other in ranked[:top]]
    return table


def expand_query(query, table, limit=6):
    base = tokens(query)
    extra = []
    for word in base:
        for other in table.get(word, []):
            if other not in base and other not in extra:
                extra.append(other)
            if len(extra) >= limit:
                break
    if not extra:
        return query
    return query.strip() + " " + " ".join(extra)


def near_duplicates(chunks, threshold=0.92):
    """Same note pasted twice shows up as a near-1 cosine. I delete those by hand."""
    pairs = []
    vectors = [(chunk, embed(chunk.get("body", ""))) for chunk in chunks]
    for i, (left, lvec) in enumerate(vectors):
        if not any(lvec):
            continue
        for right, rvec in vectors[i + 1 :]:
            if left.get("source") == right.get("source") and left.get("heading") == right.get("heading"):
                continue
            score = cosine(lvec, rvec)
            if score >= threshold:
                pairs.append(
                    {
                        "left": left.get("id"),
                        "right": right.get("id"),
                        "score": round(score, 4),
                    }
                )
    pairs.sort(key=lambda item: item["score"], reverse=True)
    return pairs


def window_chunks(text, source, size=80, overlap=20):
    words = (text or "").split()
    if not words:
        return []
    step = max(1, size - overlap)
    chunks = []
    start = 0
    while start < len(words):
        piece = words[start : start + size]
        if not piece:
            break
        chunks.append(
            {
                "id": "%s~%d" % (source, len(chunks)),
                "source": source,
                "heading": "(window %d)" % len(chunks),
                "body": " ".join(piece),
            }
        )
        if start + size >= len(words):
            break
        start += step
    return chunks


def sentence_chunks(text, source):
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    chunks = []
    for part in parts:
        body = part.strip()
        if not body:
            continue
        chunks.append(
            {
                "id": "%s!%d" % (source, len(chunks)),
                "source": source,
                "heading": "(sentence)",
                "body": body,
            }
        )
    return chunks
