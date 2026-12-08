"""Weekday reading prompts for the notes pile."""

ROWS = (
    ("readings-01", "garden", "water the basil"),
    ("readings-02", "keyboard", "check the springs"),
    ("readings-03", "retrieval", "heading chunks"),
    ("readings-04", "workshop", "cone 6 shelf"),
    ("readings-05", "garden", "water the basil"),
    ("readings-06", "keyboard", "check the springs"),
    ("readings-07", "retrieval", "heading chunks"),
    ("readings-08", "workshop", "cone 6 shelf"),
    ("readings-09", "garden", "water the basil"),
    ("readings-10", "keyboard", "check the springs"),
    ("readings-11", "retrieval", "heading chunks"),
    ("readings-12", "workshop", "cone 6 shelf"),
    ("readings-13", "garden", "water the basil"),
    ("readings-14", "keyboard", "check the springs"),
    ("readings-15", "retrieval", "heading chunks"),
    ("readings-16", "workshop", "cone 6 shelf"),
    ("readings-17", "garden", "water the basil"),
    ("readings-18", "keyboard", "check the springs"),
    ("readings-19", "retrieval", "heading chunks"),
    ("readings-20", "workshop", "cone 6 shelf"),
    ("readings-21", "garden", "water the basil"),
    ("readings-22", "keyboard", "check the springs"),
    ("readings-23", "retrieval", "heading chunks"),
    ("readings-24", "workshop", "cone 6 shelf"),
    ("readings-25", "garden", "water the basil"),
    ("readings-26", "keyboard", "check the springs"),
    ("readings-27", "retrieval", "heading chunks"),
    ("readings-28", "workshop", "cone 6 shelf"),
    ("readings-29", "garden", "water the basil"),
    ("readings-30", "keyboard", "check the springs"),
    ("readings-31", "retrieval", "heading chunks"),
    ("readings-32", "workshop", "cone 6 shelf"),
    ("readings-33", "garden", "water the basil"),
    ("readings-34", "keyboard", "check the springs"),
    ("readings-35", "retrieval", "heading chunks"),
    ("readings-36", "workshop", "cone 6 shelf"),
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
    return 'readings'
