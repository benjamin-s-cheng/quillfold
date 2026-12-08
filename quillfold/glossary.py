"""Headings become a glossary. The body under the heading is the definition."""

from quillfold.rank import tokens


def glossary(chunks):
    entries = {}
    for chunk in chunks:
        heading = (chunk.get("heading") or "").strip()
        if not heading or heading.startswith("("):
            continue
        key = heading.lower()
        bucket = entries.setdefault(key, {"term": heading, "sources": [], "bodies": []})
        source = chunk.get("source")
        if source not in bucket["sources"]:
            bucket["sources"].append(source)
        body = (chunk.get("body") or "").strip()
        if body and body not in bucket["bodies"]:
            bucket["bodies"].append(body)
    return [entries[key] for key in sorted(entries)]


def define(term, chunks):
    wanted = (term or "").strip().lower()
    if not wanted:
        return None
    for entry in glossary(chunks):
        if entry["term"].lower() == wanted or wanted in tokens(entry["term"]):
            body = entry["bodies"][0] if entry["bodies"] else ""
            sentence = body.split(".")[0].strip()
            if sentence and not sentence.endswith("."):
                sentence = sentence + "."
            return {"term": entry["term"], "definition": sentence, "sources": entry["sources"]}
    return None


def lookup_many(terms, chunks):
    found = []
    missing = []
    for term in terms:
        entry = define(term, chunks)
        if entry is None:
            missing.append(term)
        else:
            found.append(entry)
    return {"found": found, "missing": missing}
