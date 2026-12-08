"""Questions that came back with no note."""

ROWS = (
    ("misses-01", "open", "orbital mechanics"),
    ("misses-02", "answered", "basil date"),
    ("misses-03", "ignored", "weather"),
    ("misses-04", "open", "orbital mechanics"),
    ("misses-05", "answered", "basil date"),
    ("misses-06", "ignored", "weather"),
    ("misses-07", "open", "orbital mechanics"),
    ("misses-08", "answered", "basil date"),
    ("misses-09", "ignored", "weather"),
    ("misses-10", "open", "orbital mechanics"),
    ("misses-11", "answered", "basil date"),
    ("misses-12", "ignored", "weather"),
    ("misses-13", "open", "orbital mechanics"),
    ("misses-14", "answered", "basil date"),
    ("misses-15", "ignored", "weather"),
    ("misses-16", "open", "orbital mechanics"),
    ("misses-17", "answered", "basil date"),
    ("misses-18", "ignored", "weather"),
    ("misses-19", "open", "orbital mechanics"),
    ("misses-20", "answered", "basil date"),
    ("misses-21", "ignored", "weather"),
    ("misses-22", "open", "orbital mechanics"),
    ("misses-23", "answered", "basil date"),
    ("misses-24", "ignored", "weather"),
    ("misses-25", "open", "orbital mechanics"),
    ("misses-26", "answered", "basil date"),
    ("misses-27", "ignored", "weather"),
    ("misses-28", "open", "orbital mechanics"),
    ("misses-29", "answered", "basil date"),
    ("misses-30", "ignored", "weather"),
    ("misses-31", "open", "orbital mechanics"),
    ("misses-32", "answered", "basil date"),
    ("misses-33", "ignored", "weather"),
    ("misses-34", "open", "orbital mechanics"),
    ("misses-35", "answered", "basil date"),
    ("misses-36", "ignored", "weather"),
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
    return 'misses'
