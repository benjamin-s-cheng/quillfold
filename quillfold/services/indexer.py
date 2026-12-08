from quillfold.config import port
from quillfold.httputil import serve
from quillfold.pipeline import reindex
from quillfold.store import ChunkStore
from quillfold.config import db_path

STORE = None


def _store():
    global STORE
    if STORE is None:
        STORE = ChunkStore(db_path())
    return STORE


def main():
    count = reindex(_store())
    print("indexed %d chunks" % count, flush=True)

    def health(_payload):
        return {"ok": True, "chunks": len(_store().all())}

    def rebuild(_payload):
        n = reindex(_store())
        return {"ok": True, "chunks": n}

    serve(
        {
            ("GET", "/health"): health,
            ("POST", "/reindex"): rebuild,
        },
        port(8101),
    )


if __name__ == "__main__":
    main()
