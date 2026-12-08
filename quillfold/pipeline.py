import os

from quillfold.answer import extractive
from quillfold.chunking import chunk_markdown
from quillfold.config import db_path, notes_dir
from quillfold.llm import synthesize
from quillfold.rank import rank
from quillfold.store import ChunkStore


def load_notes(folder=None):
    folder = folder or notes_dir()
    chunks = []
    if not os.path.isdir(folder):
        return chunks
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        path = os.path.join(folder, name)
        with open(path, "r", encoding="utf-8") as handle:
            chunks.extend(chunk_markdown(handle.read(), name))
    return chunks


def reindex(store=None, folder=None):
    store = store or ChunkStore(db_path())
    chunks = load_notes(folder)
    store.replace_all(chunks)
    return len(chunks)


def reply(question, hits):
    drafted = synthesize(question, hits)
    if drafted is not None:
        return drafted
    return extractive(question, hits)


def ask(question, store=None, k=4):
    store = store or ChunkStore(db_path())
    hits = rank(question, store.all(), k=k)
    return reply(question, hits)
