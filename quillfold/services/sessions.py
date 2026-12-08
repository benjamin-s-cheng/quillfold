import os

from quillfold.config import db_path, port
from quillfold.dialogue import SessionBook, answer_turn
from quillfold.httputil import serve
from quillfold.pipeline import load_notes
from quillfold.store import ChunkStore

BOOK = None


def _book():
    global BOOK
    if BOOK is None:
        path = os.environ.get("QUILLFOLD_SESSIONS", db_path().replace("chunks.sqlite", "sessions.sqlite"))
        BOOK = SessionBook(path)
    return BOOK


def main():
    chunks = load_notes()

    def health(_payload):
        return {"ok": True, "sessions": len(_book().list_sessions())}

    def open_chat(payload):
        session_id = _book().open_session(payload.get("title") or "notes")
        return {"session_id": session_id}

    def message(payload):
        session_id = payload.get("session_id")
        question = (payload.get("question") or "").strip()
        if not session_id or not question:
            return {"error": "session_id and question are required"}
        history = _book().turns(session_id)
        drafted = answer_turn(question, chunks, history=history)
        _book().add_turn(session_id, "user", question)
        _book().add_turn(session_id, "assistant", drafted.get("answer", ""))
        drafted["session_id"] = session_id
        return drafted

    def feedback(payload):
        _book().add_feedback(
            payload.get("question") or "",
            bool(payload.get("helpful")),
            note=payload.get("note") or "",
            session_id=payload.get("session_id"),
        )
        return {"ok": True}

    serve(
        {
            ("GET", "/health"): health,
            ("POST", "/open"): open_chat,
            ("POST", "/message"): message,
            ("POST", "/feedback"): feedback,
        },
        port(8104),
    )


if __name__ == "__main__":
    main()
