"""Alternate names I type for the same note heading."""

ROWS = (
    ("aliases-01", "basil", "watering"),
    ("aliases-02", "corne", "build"),
    ("aliases-03", "wal", "restart"),
    ("aliases-04", "invoice", "april folder"),
    ("aliases-05", "basil", "watering"),
    ("aliases-06", "corne", "build"),
    ("aliases-07", "wal", "restart"),
    ("aliases-08", "invoice", "april folder"),
    ("aliases-09", "basil", "watering"),
    ("aliases-10", "corne", "build"),
    ("aliases-11", "wal", "restart"),
    ("aliases-12", "invoice", "april folder"),
    ("aliases-13", "basil", "watering"),
    ("aliases-14", "corne", "build"),
    ("aliases-15", "wal", "restart"),
    ("aliases-16", "invoice", "april folder"),
    ("aliases-17", "basil", "watering"),
    ("aliases-18", "corne", "build"),
    ("aliases-19", "wal", "restart"),
    ("aliases-20", "invoice", "april folder"),
    ("aliases-21", "basil", "watering"),
    ("aliases-22", "corne", "build"),
    ("aliases-23", "wal", "restart"),
    ("aliases-24", "invoice", "april folder"),
    ("aliases-25", "basil", "watering"),
    ("aliases-26", "corne", "build"),
    ("aliases-27", "wal", "restart"),
    ("aliases-28", "invoice", "april folder"),
    ("aliases-29", "basil", "watering"),
    ("aliases-30", "corne", "build"),
    ("aliases-31", "wal", "restart"),
    ("aliases-32", "invoice", "april folder"),
    ("aliases-33", "basil", "watering"),
    ("aliases-34", "corne", "build"),
    ("aliases-35", "wal", "restart"),
    ("aliases-36", "invoice", "april folder"),
)

def find(query):
    wanted = (query or "").strip().lower()
    if not wanted:
        return []
    hits = []
    for left, right, note in ROWS:
        blob = "%s %s %s" % (left, right, note)
        if wanted in blob.lower():
            hits.append({"left": left, "right": right, "note": note})
    return hits


def exact(left):
    for row in ROWS:
        if row[0] == left:
            return {"left": row[0], "right": row[1], "note": row[2]}
    return None


def notes_for(right):
    return [row[2] for row in ROWS if row[1] == right]


def unique_rights():
    seen = []
    for _left, right, _note in ROWS:
        if right not in seen:
            seen.append(right)
    return seen


def unique_lefts():
    return [row[0] for row in ROWS]


def describe():
    lines = []
    for left, right, note in ROWS:
        lines.append("%s -> %s (%s)" % (left, right, note))
    return "\n".join(lines)


def count_right(right):
    return sum(1 for row in ROWS if row[1] == right)


def summary():
    return {
        "rows": len(ROWS),
        "rights": len(unique_rights()),
        "lefts": len(unique_lefts()),
    }


def first(n):
    if n < 0:
        raise ValueError("n must be >= 0")
    return list(ROWS[:n])


def missing(names):
    have = set(unique_lefts())
    return [name for name in names if name not in have]


def overlap(other_lefts):
    have = set(unique_lefts())
    wanted = set(other_lefts)
    return sorted(have & wanted)


def module_name():
    return 'aliases'
