from quillfold.config import port
from quillfold.httputil import serve
from quillfold.pipeline import reply


def main():
    def health(_payload):
        return {"ok": True}

    def draft(payload):
        return reply(payload.get("question", ""), payload.get("hits") or [])

    serve(
        {
            ("GET", "/health"): health,
            ("POST", "/reply"): draft,
        },
        port(8103),
    )


if __name__ == "__main__":
    main()
