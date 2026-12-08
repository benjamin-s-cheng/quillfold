import os

from quillfold.config import port
from quillfold.httputil import get_json, post_json, serve

INDEXER = os.environ.get("INDEXER_URL", "http://127.0.0.1:8101")
RETRIEVER = os.environ.get("RETRIEVER_URL", "http://127.0.0.1:8102")
CHAT = os.environ.get("CHAT_URL", "http://127.0.0.1:8103")


def main():
    def health(_payload):
        parts = {}
        for name, base in (
            ("indexer", INDEXER),
            ("retriever", RETRIEVER),
            ("chat", CHAT),
        ):
            try:
                parts[name] = get_json(base + "/health", timeout=2)
            except Exception as exc:
                parts[name] = {"ok": False, "error": str(exc)}
        return {"ok": all(p.get("ok") for p in parts.values()), "parts": parts}

    def ask(payload):
        question = (payload.get("question") or "").strip()
        if not question:
            return {"error": "question is required"}
        found = post_json(
            RETRIEVER + "/search",
            {"query": question, "k": int(payload.get("k", 4))},
        )
        return post_json(CHAT + "/reply", {"question": question, "hits": found.get("hits", [])})

    def rebuild(_payload):
        return post_json(INDEXER + "/reindex", {})

    serve(
        {
            ("GET", "/health"): health,
            ("POST", "/ask"): ask,
            ("POST", "/reindex"): rebuild,
        },
        port(8100),
    )


if __name__ == "__main__":
    main()
