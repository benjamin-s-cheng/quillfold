def chunk_markdown(text, source):
    """Split a note on ATX headings. The heading stays with its body."""
    chunks = []
    heading = "(top)"
    buf = []

    def flush():
        body = "\n".join(buf).strip()
        if not body:
            return
        chunks.append(
            {
                "id": "%s#%d" % (source, len(chunks)),
                "source": source,
                "heading": heading,
                "body": body,
            }
        )

    for line in text.splitlines():
        if line.startswith("#"):
            flush()
            buf = []
            heading = line.lstrip("#").strip() or "(heading)"
        else:
            buf.append(line)
    flush()
    return chunks
