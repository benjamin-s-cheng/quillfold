"""Questions people actually asked, so the miss list is not the only record."""

import os
import sqlite3
import threading
import time
from collections import Counter

from quillfold.rank import tokens


class QueryLog:
    def __init__(self, path):
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                hits INTEGER NOT NULL,
                mode TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def add(self, question, hits, mode, created_at=None):
        now = time.time() if created_at is None else created_at
        with self._lock:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO queries (question, hits, mode, created_at) VALUES (?, ?, ?, ?)",
                    (question, int(hits), mode or "", now),
                )

    def recent(self, limit=20):
        with self._lock:
            rows = self.conn.execute(
                "SELECT question, hits, mode, created_at FROM queries ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def close(self):
        self.conn.close()


def term_counts(questions):
    counts = Counter()
    for question in questions:
        counts.update(set(tokens(question)))
    ranked = counts.most_common()
    return [{"term": term, "count": count} for term, count in ranked]


def hit_rate(rows):
    if not rows:
        return {"asked": 0, "with_hits": 0, "rate": 0.0}
    with_hits = sum(1 for row in rows if int(row.get("hits") or 0) > 0)
    return {"asked": len(rows), "with_hits": with_hits, "rate": round(with_hits / float(len(rows)), 3)}


def bundle_manifest(chunks):
    by_source = {}
    for chunk in chunks:
        bucket = by_source.setdefault(
            chunk.get("source"),
            {"source": chunk.get("source"), "chunks": 0, "headings": []},
        )
        bucket["chunks"] += 1
        heading = chunk.get("heading")
        if heading and heading not in bucket["headings"]:
            bucket["headings"].append(heading)
    return [by_source[key] for key in sorted(by_source)]
