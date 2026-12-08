"""Small edit distance for note titles and headings.

I use this when I typed 'bazil' and the note says basil. It is not a spellchecker
for a whole paragraph. Titles are short enough that the table stays cheap.
"""


def distance(left, right):
    a = (left or "").lower()
    b = (right or "").lower()
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            insert = cur[j - 1] + 1
            delete = prev[j] + 1
            replace = prev[j - 1] + (0 if ca == cb else 1)
            cur.append(min(insert, delete, replace))
        prev = cur
    return prev[-1]


def similarity(left, right):
    denom = max(len(left or ""), len(right or ""), 1)
    return round(1.0 - (distance(left, right) / float(denom)), 4)


def closest(query, choices, limit=2):
    ranked = []
    for choice in choices:
        dist = distance(query, choice)
        if dist > limit:
            continue
        ranked.append({"text": choice, "distance": dist, "similarity": similarity(query, choice)})
    ranked.sort(key=lambda row: (row["distance"], -row["similarity"]))
    return ranked


def correct_token(token, vocabulary, limit=2):
    if token in vocabulary:
        return token
    hits = closest(token, vocabulary, limit=limit)
    if not hits:
        return token
    return hits[0]["text"]


def correct_query(query, vocabulary, limit=2):
    parts = (query or "").split()
    fixed = [correct_token(part.lower(), [word.lower() for word in vocabulary], limit=limit) for part in parts]
    return " ".join(fixed)


def heading_choices(chunks):
    seen = []
    for chunk in chunks:
        heading = (chunk.get("heading") or "").strip()
        if heading and heading not in seen and not heading.startswith("("):
            seen.append(heading)
    return seen


def suggest_heading(query, chunks, limit=2):
    return closest(query, heading_choices(chunks), limit=limit)


def within(query, text, limit=1):
    return distance(query, text) <= limit


def pairwise(words, limit=2):
    """Pairs of vocabulary words that are near-copies. I use this to spot typos in headings."""
    rows = []
    ordered = list(words)
    for i, left in enumerate(ordered):
        for right in ordered[i + 1 :]:
            dist = distance(left, right)
            if 0 < dist <= limit:
                rows.append({"left": left, "right": right, "distance": dist})
    rows.sort(key=lambda row: row["distance"])
    return rows


def band(query, choices):
    """Group choices by distance so a UI can show '1 edit' separately from '2 edits'."""
    groups = {0: [], 1: [], 2: [], 3: []}
    for choice in choices:
        dist = distance(query, choice)
        if dist in groups:
            groups[dist].append(choice)
    return groups
