"""Compare the three retrievers on the same question list."""

from quillfold.evalkit import run_cases
from quillfold.indexlib import vector_search
from quillfold.rank import rank


def compare_retrievers(cases, chunks, k=4):
    lexical = run_cases(cases, chunks, mode="lexical", k=k)
    hybrid = run_cases(cases, chunks, mode="hybrid", k=k)
    vector_rows = []
    for case in cases:
        hits = vector_search(case["question"], chunks, k=k)
        sources = [hit.get("source") for hit in hits]
        expect = case["expect_source"]
        rank_at = None
        for index, source in enumerate(sources, start=1):
            if source == expect:
                rank_at = index
                break
        vector_rows.append({"id": case.get("id"), "passed": rank_at is not None, "rank": rank_at})
    vector_passed = sum(1 for row in vector_rows if row["passed"])
    return {
        "lexical": {"passed": lexical["passed"], "failed": lexical["failed"]},
        "hybrid": {"passed": hybrid["passed"], "failed": hybrid["failed"]},
        "vector": {"passed": vector_passed, "failed": len(vector_rows) - vector_passed, "rows": vector_rows},
    }


def first_source(question, chunks):
    hits = rank(question, chunks, k=1)
    if not hits:
        return None
    return hits[0].get("source")
