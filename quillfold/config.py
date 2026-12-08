import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def db_path():
    return os.environ.get("QUILLFOLD_DB", os.path.join(ROOT, "var", "chunks.sqlite"))


def notes_dir():
    return os.environ.get("QUILLFOLD_NOTES", os.path.join(ROOT, "data", "notes"))


def port(default):
    return int(os.environ.get("PORT", str(default)))
