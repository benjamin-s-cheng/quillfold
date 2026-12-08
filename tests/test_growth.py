import json
import os
import tempfile
import unittest

from quillfold.corpus import Catalog, coverage_report, file_digest, index_changes, load_snapshot, snapshot
from quillfold.dialogue import SessionBook, answer_turn, grounding_report, pack_hits, rewrite_with_history
from quillfold.evalkit import run_cases
from quillfold.indexlib import embed, expand_query, hybrid_search, near_duplicates, vector_search, window_chunks
from quillfold.chunking import chunk_markdown
from quillfold.store import ChunkStore


NOTE = """# Watering

Tomatoes in the east bed get water in the morning.
Basil in the same bed wants water when the top inch is dry. I potted the basil on 2 March 2026.

# Feed

I use a half-strength liquid feed on Sundays.
"""


class VectorTests(unittest.TestCase):
    def test_embed_is_stable_and_normalized(self):
        first = embed("basil potting date")
        second = embed("basil potting date")
        self.assertEqual(first, second)
        self.assertAlmostEqual(sum(value * value for value in first), 1.0, places=5)

    def test_hybrid_finds_the_watering_chunk(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        hits = hybrid_search("potted the basil", chunks, k=2)
        self.assertEqual(hits[0]["heading"], "Watering")
        self.assertIn("lexical", hits[0])
        self.assertIn("vector", hits[0])

    def test_vector_search_returns_something_for_a_real_query(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        hits = vector_search("basil", chunks, k=1)
        self.assertTrue(hits)
        self.assertGreater(hits[0]["vector"], 0)

    def test_windows_overlap(self):
        text = " ".join(["word%d" % i for i in range(100)])
        chunks = window_chunks(text, "scratch.md", size=30, overlap=10)
        self.assertGreater(len(chunks), 2)
        self.assertIn("word0", chunks[0]["body"])
        self.assertNotEqual(chunks[0]["body"], chunks[1]["body"])

    def test_synonym_expansion_appends_neighbors(self):
        expanded = expand_query("basil", {"basil": ["potting", "bed"]})
        self.assertIn("potting", expanded)

    def test_duplicate_detector_flags_copies(self):
        body = "The shop kiln tops out at cone 6 and Saturday firings start at 7."
        chunks = [
            {"id": "a#0", "source": "a.md", "heading": "Kiln", "body": body},
            {"id": "b#0", "source": "b.md", "heading": "Copy", "body": body},
        ]
        pairs = near_duplicates(chunks, threshold=0.99)
        self.assertEqual(len(pairs), 1)


class DialogueTests(unittest.TestCase):
    def test_pronoun_followup_keeps_the_previous_topic(self):
        history = [{"role": "user", "text": "potted the basil"}, {"role": "assistant", "text": "2 March 2026"}]
        rewritten = rewrite_with_history("what about it", history)
        self.assertIn("basil", rewritten)
        self.assertTrue(rewrite_with_history("liquid feed on sundays", history).startswith("liquid"))

    def test_pack_respects_the_budget(self):
        hits = [
            {"id": "1", "heading": "A", "body": "word " * 200},
            {"id": "2", "heading": "B", "body": "other " * 200},
        ]
        packed = pack_hits(hits, budget=120)
        self.assertEqual(len(packed), 1)

    def test_grounding_flags_a_sentence_from_nowhere(self):
        report = grounding_report(
            "The basil was potted in March. The rocket launched at dawn.",
            [{"heading": "Watering", "body": "I potted the basil on 2 March 2026."}],
        )
        self.assertFalse(report["ok"])
        self.assertTrue(any("rocket" in line for line in report["unsupported"]))

    def test_session_round_trip_and_feedback(self):
        path = os.path.join(tempfile.mkdtemp(), "sessions.sqlite")
        book = SessionBook(path)
        session_id = book.open_session("bench")
        book.add_turn(session_id, "user", "potted the basil")
        book.add_turn(session_id, "assistant", "2 March 2026")
        self.assertEqual(len(book.turns(session_id)), 2)
        book.add_feedback("potted the basil", True, note="date was right", session_id=session_id)
        self.assertEqual(book.feedback_rows()[0]["helpful"], 1)
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        drafted = answer_turn("potted the basil", chunks, history=book.turns(session_id))
        self.assertIn("2 March 2026", drafted["answer"])
        self.assertIn("grounding", drafted)
        book.close()


class CatalogTests(unittest.TestCase):
    def test_incremental_index_skips_unchanged_files(self):
        folder = tempfile.mkdtemp()
        notes = os.path.join(folder, "notes")
        os.makedirs(notes)
        path = os.path.join(notes, "tomatoes.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(NOTE)
        store = ChunkStore(os.path.join(folder, "chunks.sqlite"))
        catalog = Catalog(os.path.join(folder, "catalog.sqlite"))
        first = index_changes(notes, catalog, store)
        self.assertGreater(first["indexed"], 0)
        second = index_changes(notes, catalog, store)
        self.assertEqual(second["indexed"], 0)
        digest = file_digest(path)
        self.assertEqual(catalog.known()["tomatoes.md"]["digest"], digest)
        out = os.path.join(folder, "snap.jsonl")
        self.assertGreater(snapshot(store, out), 0)
        self.assertEqual(len(load_snapshot(out)), len(store.all()))
        store.close()
        catalog.close()

    def test_eval_cases_hit_expected_files(self):
        from quillfold.config import notes_dir
        from quillfold.evalkit import cases_path
        from quillfold.pipeline import load_notes
        from quillfold.config import ROOT

        chunks = load_notes()
        with open(cases_path(ROOT), "r", encoding="utf-8") as handle:
            cases = json.load(handle)
        lexical = run_cases(cases, chunks, mode="lexical")
        hybrid = run_cases(cases, chunks, mode="hybrid")
        self.assertEqual(lexical["failed"], 0)
        self.assertEqual(hybrid["failed"], 0)
        self.assertTrue(os.path.isdir(notes_dir()))

    def test_coverage_counts_a_miss(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")

        def ask(question):
            from quillfold.rank import rank

            hits = rank(question, chunks, k=2)
            if not hits:
                return {"sources": [], "mode": "extractive"}
            return {"sources": [{"source": hits[0]["source"]}], "mode": "lexical"}

        report = coverage_report(["potted the basil", "orbital mechanics"], ask)
        self.assertEqual(report["hit"], 1)
        self.assertEqual(report["miss"], 1)


if __name__ == "__main__":
    unittest.main()
