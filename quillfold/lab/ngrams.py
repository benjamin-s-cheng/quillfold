"""Character n-grams over note text. Useful when a word is misspelled."""

from collections import Counter, defaultdict


def chars(text):
    return "".join(ch for ch in (text or "").lower() if ch.isalnum() or ch.isspace())


def grams(text, n=3):
    raw = " " + " ".join(chars(text).split()) + " "
    if len(raw) < n:
        return []
    return [raw[i : i + n] for i in range(0, len(raw) - n + 1)]


class NgramIndex:
    def __init__(self, n=3):
        self.n = n
        self.postings = defaultdict(Counter)
        self.lengths = {}
        self.docs = {}

    def add(self, doc_id, text):
        counts = Counter(grams(text, self.n))
        self.docs[doc_id] = text
        self.lengths[doc_id] = sum(counts.values()) or 1
        for gram, count in counts.items():
            self.postings[gram][doc_id] += count

    def add_many(self, rows):
        for doc_id, text in rows:
            self.add(doc_id, text)
        return len(self.docs)

    def score(self, query):
        wanted = Counter(grams(query, self.n))
        if not wanted:
            return []
        totals = Counter()
        for gram, count in wanted.items():
            for doc_id, seen in self.postings.get(gram, {}).items():
                totals[doc_id] += min(count, seen)
        ranked = []
        for doc_id, overlap in totals.items():
            ranked.append(
                {
                    "id": doc_id,
                    "score": round(overlap / float(self.lengths[doc_id]), 4),
                    "overlap": overlap,
                }
            )
        ranked.sort(key=lambda row: (row["score"], row["overlap"]), reverse=True)
        return ranked

    def search(self, query, k=5):
        return self.score(query)[:k]

    def contains(self, doc_id):
        return doc_id in self.docs

    def vocabulary(self):
        return len(self.postings)

    def drop(self, doc_id):
        if doc_id not in self.docs:
            return False
        for gram, posting in list(self.postings.items()):
            if doc_id in posting:
                del posting[doc_id]
            if not posting:
                del self.postings[gram]
        del self.docs[doc_id]
        del self.lengths[doc_id]
        return True


def build_index(chunks, n=3):
    index = NgramIndex(n=n)
    for chunk in chunks:
        text = "%s %s" % (chunk.get("heading") or "", chunk.get("body") or "")
        index.add(chunk.get("id") or text[:12], text)
    return index


def best_id(index, query):
    hits = index.search(query, k=1)
    if not hits:
        return None
    return hits[0]["id"]


def rescore(index, queries):
    rows = []
    for query in queries:
        top = index.search(query, k=1)
        rows.append({"query": query, "top": top[0]["id"] if top else None, "score": top[0]["score"] if top else 0})
    return rows
