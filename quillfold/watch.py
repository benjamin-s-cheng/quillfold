"""Which note files moved since the last look. Digests live in the catalog."""

import os


def listing(folder):
    found = {}
    if not os.path.isdir(folder):
        return found
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        path = os.path.join(folder, name)
        found[name] = {"size": os.path.getsize(path), "mtime": os.path.getmtime(path)}
    return found


def changes(before, after):
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = []
    for name in sorted(set(before) & set(after)):
        if before[name] != after[name]:
            changed.append(name)
    return {"added": added, "removed": removed, "changed": changed}
