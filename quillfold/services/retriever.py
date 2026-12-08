from quillfold.config import db_path, port
from quillfold.httputil import serve
from quillfold.rank import rank
from quillfold.store import ChunkStore

STORE = ChunkStore(db_path())


def main():
    def health(_payload):
        return {"ok": True, "chunks": len(STORE.all())}

    def search(payload):
        hits = rank(payload.get("query", ""), STORE.all(), k=int(payload.get("k", 4)))
        return {"hits": hits}

    serve(
        {
            ("GET", "/health"): health,
            ("POST", "/search"): search,
        },
        port(8102),
    )


if __name__ == "__main__":
    main()
