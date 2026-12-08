"""Multi-turn notes chat.

A turn is stored, the question is rewritten with the last user lines,
hits are packed into a character budget, and the draft is checked
against those hits before it is returned.
"""

import os
import re
import sqlite3
import threading
import time
import uuid

from quillfold.answer import extractive
from quillfold.indexlib import expand_query, hybrid_search
from quillfold.llm import synthesize
from quillfold.rank import tokens

BUDGET = 900


class SessionBook:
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
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                question TEXT NOT NULL,
                helpful INTEGER NOT NULL,
                note TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def open_session(self, title):
        session_id = uuid.uuid4().hex[:12]
        with self._lock:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO sessions (id, title, created_at) VALUES (?, ?, ?)",
                    (session_id, (title or "notes")[:80], time.time()),
                )
        return session_id

    def add_turn(self, session_id, role, text):
        with self._lock:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO turns (session_id, role, text, created_at) VALUES (?, ?, ?, ?)",
                    (session_id, role, text, time.time()),
                )

    def turns(self, session_id, limit=12):
        with self._lock:
            rows = self.conn.execute(
                """
                SELECT role, text, created_at FROM turns
                WHERE session_id = ? ORDER BY id DESC LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        found = [dict(row) for row in rows]
        found.reverse()
        return found

    def list_sessions(self):
        with self._lock:
            rows = self.conn.execute(
                "SELECT id, title, created_at FROM sessions ORDER BY created_at"
            ).fetchall()
        return [dict(row) for row in rows]

    def add_feedback(self, question, helpful, note="", session_id=None):
        with self._lock:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO feedback (session_id, question, helpful, note, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (session_id, question, 1 if helpful else 0, note or "", time.time()),
                )

    def feedback_rows(self):
        with self._lock:
            rows = self.conn.execute(
                "SELECT session_id, question, helpful, note, created_at FROM feedback ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    def close(self):
        self.conn.close()


def rewrite_with_history(question, history):
    prior = [turn["text"] for turn in history if turn.get("role") == "user"][-2:]
    if not prior:
        return question
    # Pronouns only. A full question should not get the last topic glued on.
    raw = set(re.findall(r"[a-z0-9']+", (question or "").lower()))
    pronouns = {"it", "that", "those", "them", "this", "they"}
    if not (raw & pronouns):
        return question
    return prior[-1].strip() + ". " + question.strip()


def pack_hits(hits, budget=BUDGET):
    packed = []
    used = 0
    for hit in hits:
        if used >= budget:
            break
        body = (hit.get("body") or "").strip()
        heading = hit.get("heading") or ""
        block_len = len(heading) + 1 + len(body)
        if used + block_len > budget:
            remaining = budget - used - len(heading) - 1
            if remaining < 40:
                break
            trimmed = body[:remaining]
            if " " in trimmed:
                trimmed = trimmed.rsplit(" ", 1)[0]
            hit = dict(hit)
            hit["body"] = trimmed
            hit["trimmed"] = True
            packed.append(hit)
            break
        packed.append(hit)
        used += block_len
    return packed


def grounding_report(answer, hits):
    """Each answer sentence should share a content word with some packed hit."""
    import re

    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", answer or "") if part.strip()]
    if not sentences:
        return {"ok": False, "unsupported": []}
    have = set()
    for hit in hits:
        have.update(tokens((hit.get("body") or "") + " " + (hit.get("heading") or "")))
    unsupported = []
    for sentence in sentences:
        needed = tokens(sentence)
        if not needed:
            continue
        if not (set(needed) & have):
            unsupported.append(sentence)
    return {"ok": not unsupported, "unsupported": unsupported}


def answer_turn(question, chunks, history=None, synonym_table=None, k=4):
    history = history or []
    rewritten = rewrite_with_history(question, history)
    if synonym_table:
        rewritten = expand_query(rewritten, synonym_table)
    hits = hybrid_search(rewritten, chunks, k=k)
    packed = pack_hits(hits)
    drafted = synthesize(question, packed)
    if drafted is None:
        drafted = extractive(question, packed)
    report = grounding_report(drafted.get("answer", ""), packed)
    if report["unsupported"] and drafted.get("mode") == "extractive":
        # Extractive mode quotes the notes, so a miss here means the pack was empty.
        pass
    drafted["rewritten"] = rewritten
    drafted["grounding"] = report
    drafted["packed"] = len(packed)
    return drafted
