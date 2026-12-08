import re

from quillfold.rank import tokens


def best_sentence(body, query):
    parts = re.split(r"(?<=[.!?])\s+", body.strip())
    parts = [p.strip() for p in parts if p.strip()]
    if not parts:
        return body.strip()
    q = set(tokens(query))

    def score(part):
        return sum(1 for t in q if t in set(tokens(part)))

    return max(parts, key=score)


def extractive(question, hits):
    if not hits:
        return {
            "answer": "I don't have a note that covers that.",
            "sources": [],
            "mode": "extractive",
        }
    sentences = []
    sources = []
    for hit in hits[:3]:
        sentences.append(best_sentence(hit.get("body", ""), question))
        sources.append(
            {
                "source": hit.get("source"),
                "heading": hit.get("heading"),
                "score": hit.get("score"),
            }
        )
    # Drop duplicate sentences when two chunks say the same thing.
    seen = []
    for sentence in sentences:
        if sentence not in seen:
            seen.append(sentence)
    return {"answer": " ".join(seen), "sources": sources, "mode": "extractive"}
