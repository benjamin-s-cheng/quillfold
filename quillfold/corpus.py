"""Catalog, incremental reindex, export, and a short unread report."""

import hashlib
import json
import os
import sqlite3
import threading
import time

from quillfold.chunking import chunk_markdown
from quillfold.pipeline import load_notes


def file_digest(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


class Catalog:
    def __init__(self, path):
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                source TEXT PRIMARY KEY,
                digest TEXT NOT NULL,
                chunks INTEGER NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS misses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def known(self):
        with self._lock:
            rows = self.conn.execute("SELECT source, digest, chunks, updated_at FROM documents").fetchall()
        return {row["source"]: dict(row) for row in rows}

    def upsert(self, source, digest, chunks):
        with self._lock:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO documents (source, digest, chunks, updated_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(source) DO UPDATE SET
                        digest = excluded.digest,
                        chunks = excluded.chunks,
                        updated_at = excluded.updated_at
                    """,
                    (source, digest, chunks, time.time()),
                )

    def note_miss(self, question):
        with self._lock:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO misses (question, created_at) VALUES (?, ?)",
                    (question, time.time()),
                )

    def misses(self, limit=20):
        with self._lock:
            rows = self.conn.execute(
                "SELECT question, created_at FROM misses ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def close(self):
        self.conn.close()


def changed_files(folder, catalog):
    known = catalog.known()
    changed = []
    removed = set(known)
    if not os.path.isdir(folder):
        return {"changed": [], "removed": sorted(removed)}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        removed.discard(name)
        path = os.path.join(folder, name)
        digest = file_digest(path)
        previous = known.get(name)
        if previous is None or previous["digest"] != digest:
            changed.append({"source": name, "path": path, "digest": digest})
    return {"changed": changed, "removed": sorted(removed)}


def index_changes(folder, catalog, store):
    """Rechunk only files whose digest moved. Full replace stays on pipeline.reindex."""
    delta = changed_files(folder, catalog)
    if not delta["changed"] and not delta["removed"]:
        return {"indexed": 0, "removed": []}
    current = [chunk for chunk in store.all() if chunk["source"] not in delta["removed"]]
    dirty = set(item["source"] for item in delta["changed"]) | set(delta["removed"])
    current = [chunk for chunk in current if chunk["source"] not in dirty]
    added = 0
    for item in delta["changed"]:
        with open(item["path"], "r", encoding="utf-8") as handle:
            chunks = chunk_markdown(handle.read(), item["source"])
        current.extend(chunks)
        catalog.upsert(item["source"], item["digest"], len(chunks))
        added += len(chunks)
    store.replace_all(current)
    return {"indexed": added, "removed": delta["removed"], "files": len(delta["changed"])}


def snapshot(store, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    chunks = store.all()
    with open(path, "w", encoding="utf-8") as handle:
        for chunk in chunks:
            handle.write(json.dumps(chunk, ensure_ascii=True) + "\n")
    return len(chunks)


def load_snapshot(path):
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def coverage_report(questions, ask_fn):
    """Ask a fixed list and count how many came back with a source."""
    rows = []
    for question in questions:
        result = ask_fn(question)
        sources = result.get("sources") or []
        rows.append(
            {
                "question": question,
                "hit": bool(sources),
                "mode": result.get("mode"),
                "sources": [item.get("source") for item in sources],
            }
        )
    hits = sum(1 for row in rows if row["hit"])
    return {"asked": len(rows), "hit": hits, "miss": len(rows) - hits, "rows": rows}


def default_questions():
    return [
        "potted the basil",
        "what springs are in the corne",
        "where did shift end up",
        "liquid feed on sundays",
        "orbital mechanics of the greenhouse",
    ]
