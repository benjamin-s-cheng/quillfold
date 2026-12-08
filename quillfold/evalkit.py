"""Tiny offline check for the notes bot.

I keep a handful of questions next to the notes. This does not call a
model. It checks that the expected file shows up in the top hits.
"""

import json
import os

from quillfold.indexlib import hybrid_search
from quillfold.rank import rank


def load_cases(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def run_cases(cases, chunks, mode="lexical", k=4):
    search = hybrid_search if mode == "hybrid" else rank
    rows = []
    for case in cases:
        hits = search(case["question"], chunks, k=k)
        sources = [hit.get("source") for hit in hits]
        expect = case["expect_source"]
        rank_at = None
        for index, source in enumerate(sources, start=1):
            if source == expect:
                rank_at = index
                break
        rows.append(
            {
                "id": case.get("id") or case["question"][:24],
                "expect_source": expect,
                "rank": rank_at,
                "passed": rank_at is not None,
                "top": sources[0] if sources else None,
            }
        )
    passed = sum(1 for row in rows if row["passed"])
    return {"mode": mode, "passed": passed, "failed": len(rows) - passed, "rows": rows}


def cases_path(root):
    return os.path.join(root, "data", "eval", "questions.json")
