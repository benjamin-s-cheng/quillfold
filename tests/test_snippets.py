import os
import tempfile
import unittest

from quillfold.chunking import chunk_markdown
from quillfold.glossary import define, glossary, lookup_many
from quillfold.snippets import snippet, snippets_for
from quillfold.watch import changes, listing


NOTE = """# Watering

Tomatoes in the east bed get water in the morning.
Basil in the same bed wants water when the top inch is dry. I potted the basil on 2 March 2026.
"""


class SnippetTests(unittest.TestCase):
    def test_window_contains_the_date(self):
        found = snippet(NOTE, "potted the basil", radius=24)
        self.assertIn("basil", found["text"].lower())
        self.assertIsNotNone(found["start"])
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        rows = snippets_for("basil", chunks, radius=20)
        self.assertTrue(rows)
        self.assertEqual(rows[0]["source"], "tomatoes.md")

    def test_empty_query_window(self):
        self.assertEqual(snippet("hello", "   ")["text"], "")


class GlossaryTests(unittest.TestCase):
    def test_heading_is_the_term(self):
        chunks = chunk_markdown(NOTE, "tomatoes.md")
        terms = [entry["term"] for entry in glossary(chunks)]
        self.assertIn("Watering", terms)
        defined = define("watering", chunks)
        self.assertIn("Tomatoes", defined["definition"])
        self.assertEqual(lookup_many(["watering", "orbit"], chunks)["missing"], ["orbit"])


class WatchTests(unittest.TestCase):
    def test_new_file_is_added(self):
        folder = tempfile.mkdtemp()
        before = listing(folder)
        path = os.path.join(folder, "a.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("hello\n")
        after = listing(folder)
        delta = changes(before, after)
        self.assertEqual(delta["added"], ["a.md"])
        self.assertEqual(delta["removed"], [])
        os.utime(path, (1, 1))
        later = listing(folder)
        self.assertEqual(changes(after, later)["changed"], ["a.md"])


if __name__ == "__main__":
    unittest.main()
