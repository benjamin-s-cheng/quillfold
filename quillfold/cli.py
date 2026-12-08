import os
import sys

from quillfold.config import ROOT, db_path, notes_dir
from quillfold.corpus import Catalog, coverage_report, default_questions, index_changes
from quillfold.dialogue import answer_turn
from quillfold.evalkit import cases_path, load_cases, run_cases
from quillfold.indexlib import hybrid_search
from quillfold.pipeline import ask, load_notes, reindex
from quillfold.store import ChunkStore


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: python -m quillfold.cli index | sync | ask <q> | hybrid <q> | eval | report")
        return 0
    if argv[0] == "index":
        print("indexed %d chunks" % reindex())
        return 0
    if argv[0] == "sync":
        store = ChunkStore(db_path())
        catalog = Catalog(os.path.join(ROOT, "var", "catalog.sqlite"))
        print(index_changes(notes_dir(), catalog, store))
        store.close()
        catalog.close()
        return 0
    if argv[0] == "eval":
        chunks = load_notes()
        cases = load_cases(cases_path(ROOT))
        for mode in ("lexical", "hybrid"):
            summary = run_cases(cases, chunks, mode=mode)
            print("%s %d passed, %d failed" % (mode, summary["passed"], summary["failed"]))
            for row in summary["rows"]:
                mark = "ok" if row["passed"] else "FAIL"
                print("  %s %-12s rank=%s top=%s" % (mark, row["id"], row["rank"], row["top"]))
        return 0
    if argv[0] == "report":
        store = ChunkStore(db_path())
        if not store.all():
            reindex(store)

        def _ask(question):
            return ask(question, store)

        summary = coverage_report(default_questions(), _ask)
        print("%d hit, %d miss" % (summary["hit"], summary["miss"]))
        for row in summary["rows"]:
            print("%s  %s" % ("hit" if row["hit"] else "miss", row["question"]))
        store.close()
        return 0
    if argv[0] == "hybrid":
        question = " ".join(argv[1:]).strip()
        chunks = load_notes()
        hits = hybrid_search(question, chunks, k=4)
        drafted = answer_turn(question, chunks)
        print(drafted["answer"])
        print("rewritten: %s" % drafted["rewritten"])
        print("grounding_ok: %s" % drafted["grounding"]["ok"])
        for hit in hits:
            print("- %s (%s) score=%s" % (hit["source"], hit["heading"], hit["score"]))
        return 0
    if argv[0] == "ask":
        question = " ".join(argv[1:]).strip()
        if not question:
            print("ask needs a question", file=sys.stderr)
            return 2
        result = ask(question)
        print(result["answer"])
        print("mode: %s" % result["mode"])
        for source in result["sources"]:
            print("- %s (%s)" % (source["source"], source["heading"]))
        return 0
    print("unknown command: %s" % argv[0], file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
