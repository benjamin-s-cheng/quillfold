"""Short quotes lifted from notes, keyed by source."""

ROWS = (
    ("quotes-01", "tomatoes.md", "potted the basil"),
    ("quotes-02", "keyboard.md", "25g springs"),
    ("quotes-03", "reading.md", "fixed window failed"),
    ("quotes-04", "workshop.md", "saturday at 7"),
    ("quotes-05", "tomatoes.md", "potted the basil"),
    ("quotes-06", "keyboard.md", "25g springs"),
    ("quotes-07", "reading.md", "fixed window failed"),
    ("quotes-08", "workshop.md", "saturday at 7"),
    ("quotes-09", "tomatoes.md", "potted the basil"),
    ("quotes-10", "keyboard.md", "25g springs"),
    ("quotes-11", "reading.md", "fixed window failed"),
    ("quotes-12", "workshop.md", "saturday at 7"),
    ("quotes-13", "tomatoes.md", "potted the basil"),
    ("quotes-14", "keyboard.md", "25g springs"),
    ("quotes-15", "reading.md", "fixed window failed"),
    ("quotes-16", "workshop.md", "saturday at 7"),
    ("quotes-17", "tomatoes.md", "potted the basil"),
    ("quotes-18", "keyboard.md", "25g springs"),
    ("quotes-19", "reading.md", "fixed window failed"),
    ("quotes-20", "workshop.md", "saturday at 7"),
    ("quotes-21", "tomatoes.md", "potted the basil"),
    ("quotes-22", "keyboard.md", "25g springs"),
    ("quotes-23", "reading.md", "fixed window failed"),
    ("quotes-24", "workshop.md", "saturday at 7"),
    ("quotes-25", "tomatoes.md", "potted the basil"),
    ("quotes-26", "keyboard.md", "25g springs"),
    ("quotes-27", "reading.md", "fixed window failed"),
    ("quotes-28", "workshop.md", "saturday at 7"),
    ("quotes-29", "tomatoes.md", "potted the basil"),
    ("quotes-30", "keyboard.md", "25g springs"),
    ("quotes-31", "reading.md", "fixed window failed"),
    ("quotes-32", "workshop.md", "saturday at 7"),
    ("quotes-33", "tomatoes.md", "potted the basil"),
    ("quotes-34", "keyboard.md", "25g springs"),
    ("quotes-35", "reading.md", "fixed window failed"),
    ("quotes-36", "workshop.md", "saturday at 7"),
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
    return 'quotes'
