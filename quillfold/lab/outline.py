"""Turn markdown headings into a tree. Depth is the number of hash marks."""


def heading_level(line):
    stripped = line.strip()
    if not stripped.startswith("#"):
        return None
    marks = 0
    for ch in stripped:
        if ch == "#":
            marks += 1
        else:
            break
    if marks == 0 or marks > 6:
        return None
    title = stripped[marks:].strip()
    if not title:
        return None
    return marks, title


def parse_outline(text):
    nodes = []
    stack = []
    for index, line in enumerate((text or "").splitlines()):
        found = heading_level(line)
        if found is None:
            if stack:
                stack[-1]["lines"].append(line)
            continue
        level, title = found
        node = {"level": level, "title": title, "line": index + 1, "lines": [], "children": []}
        while stack and stack[-1]["level"] >= level:
            stack.pop()
        if stack:
            stack[-1]["children"].append(node)
        else:
            nodes.append(node)
        stack.append(node)
    return nodes


def flatten(nodes):
    rows = []

    def walk(node, depth):
        rows.append({"depth": depth, "title": node["title"], "line": node["line"], "body_lines": len(node["lines"])})
        for child in node["children"]:
            walk(child, depth + 1)

    for node in nodes:
        walk(node, 0)
    return rows


def titles(nodes):
    return [row["title"] for row in flatten(nodes)]


def find_title(nodes, title):
    wanted = (title or "").strip().lower()
    for row in flatten(nodes):
        if row["title"].lower() == wanted:
            return row
    return None


def max_depth(nodes):
    rows = flatten(nodes)
    if not rows:
        return 0
    return max(row["depth"] for row in rows)


def render(nodes):
    lines = []
    for row in flatten(nodes):
        lines.append("%s%s" % ("  " * row["depth"], row["title"]))
    return "\n".join(lines)


def section_bodies(nodes):
    """Immediate body lines under each heading, children not included."""
    found = []

    def walk(node):
        body = "\n".join(line for line in node["lines"] if line.strip()).strip()
        found.append({"title": node["title"], "body": body})
        for child in node["children"]:
            walk(child)

    for node in nodes:
        walk(node)
    return found


def orphan_lines(text):
    """Lines that appear before the first heading."""
    rows = []
    for line in (text or "").splitlines():
        if heading_level(line):
            break
        if line.strip():
            rows.append(line.strip())
    return rows
