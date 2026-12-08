import os
import tempfile
import unittest

from quillfold.answer import extractive
from quillfold.chunking import chunk_markdown
from quillfold.pipeline import ask, reindex
from quillfold.rank import rank
from quillfold.store import ChunkStore


NOTE = """# Watering

Tomatoes in the east bed get water in the morning.
Basil in the same bed wants water when the top inch is dry. I potted the basil on 2 March 2026.

# Feed

I use a half-strength liquid feed on Sundays.
"""


class ChunkTests(unittest.TestCase):
    def test_headings_stay_with_body(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0]["heading"], "Watering")
        self.assertIn("potted the basil", chunks[0]["body"])
        self.assertNotIn("potted the basil", chunks[1]["body"])


class RankTests(unittest.TestCase):
    def test_basil_beats_feed(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        hits = rank("potted the basil", chunks, k=2)
        self.assertTrue(hits)
        self.assertEqual(hits[0]["heading"], "Watering")

    def test_empty_query(self):
        self.assertEqual(rank("   ", chunk_markdown(NOTE, "tomatoes.md")), [])


class AnswerTests(unittest.TestCase):
    def test_quotes_the_date(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        hits = rank("potted the basil", chunks)
        result = extractive("potted the basil", hits)
        self.assertIn("2 March 2026", result["answer"])
        self.assertEqual(result["sources"][0]["source"], "tomatoes.md")
        self.assertEqual(result["mode"], "extractive")

    def test_miss_stays_quiet(self):
        result = extractive("orbital mechanics", [])
        self.assertEqual(result["sources"], [])


class StoreTests(unittest.TestCase):
    def test_round_trip(self):
        folder = tempfile.mkdtemp()
        notes = os.path.join(folder, "notes")
        os.makedirs(notes)
        with open(os.path.join(notes, "tomatoes.md"), "w", encoding="utf-8") as handle:
            handle.write(NOTE)
        store = ChunkStore(os.path.join(folder, "chunks.sqlite"))
        count = reindex(store, notes)
        self.assertEqual(count, 2)
        result = ask("potted the basil", store)
        self.assertIn("2 March 2026", result["answer"])
        store.close()


if __name__ == "__main__":
    unittest.main()
