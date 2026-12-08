import os
import sqlite3
import threading


class ChunkStore:
    def __init__(self, path):
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.path = path
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                heading TEXT NOT NULL,
                body TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def replace_all(self, chunks):
        with self._lock:
            with self.conn:
                self.conn.execute("DELETE FROM chunks")
                self.conn.executemany(
                    "INSERT INTO chunks (id, source, heading, body) VALUES (:id, :source, :heading, :body)",
                    chunks,
                )

    def all(self):
        with self._lock:
            rows = self.conn.execute(
                "SELECT id, source, heading, body FROM chunks ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    def close(self):
        self.conn.close()
