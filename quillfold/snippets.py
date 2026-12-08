"""A short window around the first query word, for the margin of a note."""

from quillfold.rank import tokens


def snippet(text, query, radius=48):
    body = text or ""
    if not body.strip():
        return {"text": "", "start": None}
    lowered = body.lower()
    start = None
    for tok in tokens(query):
        at = lowered.find(tok)
        if at >= 0:
            start = at
            break
    if start is None:
        return {"text": "", "start": None}
    left = max(0, start - radius)
    right = min(len(body), start + radius)
    piece = body[left:right].strip()
    if left > 0:
        piece = "..." + piece
    if right < len(body):
        piece = piece + "..."
    return {"text": piece, "start": start}


def snippets_for(question, hits, radius=48):
    rows = []
    for hit in hits:
        found = snippet(hit.get("body") or "", question, radius=radius)
        if not found["text"]:
            continue
        rows.append(
            {
                "id": hit.get("id"),
                "source": hit.get("source"),
                "heading": hit.get("heading"),
                "snippet": found["text"],
                "start": found["start"],
            }
        )
    return rows
