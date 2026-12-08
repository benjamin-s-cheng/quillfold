import json
import os
from urllib.request import Request, urlopen


def synthesize(question, hits):
    """Return a model reply, or None when no key is configured.

    The fallback lives in answer.extractive. I don't want a missing key
    to look like an outage.
    """
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key or not hits:
        return None
    context = "\n\n".join(
        "[%s :: %s]\n%s" % (h.get("source"), h.get("heading"), h.get("body", ""))
        for h in hits
    )
    body = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Answer only from the notes. If they do not say, say you do not know. "
                    "Mention the source file name."
                ),
            },
            {
                "role": "user",
                "content": "Notes:\n%s\n\nQuestion: %s" % (context, question),
            },
        ],
    }
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    req = Request(
        base + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer %s" % key,
        },
    )
    with urlopen(req, timeout=30) as res:
        payload = json.loads(res.read().decode())
    text = payload["choices"][0]["message"]["content"].strip()
    sources = [
        {"source": h.get("source"), "heading": h.get("heading"), "score": h.get("score")}
        for h in hits
    ]
    return {"answer": text, "sources": sources, "mode": "model"}
