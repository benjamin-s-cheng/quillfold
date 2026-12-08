import os

from quillfold.config import db_path, notes_dir, port
from quillfold.corpus import Catalog, changed_files, index_changes
from quillfold.httputil import serve
from quillfold.store import ChunkStore

CATALOG = None
STORE = None


def _paths():
    global CATALOG, STORE
    if CATALOG is None:
        CATALOG = Catalog(os.environ.get("QUILLFOLD_CATALOG", db_path().replace("chunks.sqlite", "catalog.sqlite")))
        STORE = ChunkStore(db_path())
    return CATALOG, STORE


def main():
    def health(_payload):
        catalog, _store = _paths()
        return {"ok": True, "documents": len(catalog.known())}

    def diff(_payload):
        catalog, _store = _paths()
        return changed_files(notes_dir(), catalog)

    def sync(_payload):
        catalog, store = _paths()
        return index_changes(notes_dir(), catalog, store)

    def misses(_payload):
        catalog, _store = _paths()
        return {"misses": catalog.misses()}

    serve(
        {
            ("GET", "/health"): health,
            ("GET", "/diff"): diff,
            ("POST", "/sync"): sync,
            ("GET", "/misses"): misses,
        },
        port(8105),
    )


if __name__ == "__main__":
    main()
