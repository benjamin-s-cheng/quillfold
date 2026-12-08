import re

WORD = re.compile(r"[a-z0-9']+")
STOP = {
    "the",
    "a",
    "an",
    "to",
    "of",
    "and",
    "or",
    "in",
    "on",
    "for",
    "is",
    "it",
    "my",
    "i",
    "when",
    "did",
    "do",
}


def tokens(text):
    return [t for t in WORD.findall(text.lower()) if t not in STOP]


def rank(query, chunks, k=4):
    q = tokens(query)
    if not q:
        return []
    qset = set(q)
    scored = []
    for chunk in chunks:
        body = set(tokens(chunk.get("body", "")))
        if not body:
            continue
        overlap = sum(1 for t in qset if t in body)
        if overlap == 0:
            continue
        score = overlap / float(len(qset))
        heading = set(tokens(chunk.get("heading", "")))
        if qset & heading:
            score += 0.15
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, chunk in scored[:k]:
        hit = dict(chunk)
        hit["score"] = round(score, 3)
        out.append(hit)
    return out
