import os
import tempfile
import unittest

from quillfold.chunking import chunk_markdown
from quillfold.compare import compare_retrievers
from quillfold.config import ROOT
from quillfold.evalkit import cases_path, load_cases
from quillfold.links import related, see_also
from quillfold.pipeline import load_notes
from quillfold.usage import QueryLog, bundle_manifest, hit_rate, term_counts


NOTE_A = """# Kiln

The shop kiln tops out at cone 6. Saturday firings start at 7.
"""
NOTE_B = """# Tiles

Test tiles for the kiln go on the cool shelf. Cone 6 tiles live there.
"""


class LinkTests(unittest.TestCase):
    def test_kiln_note_points_at_tiles(self):
        chunks = chunk_markdown(NOTE_A, "kiln.md") + chunk_markdown(NOTE_B, "tiles.md")
        hits = related(chunks[0], chunks, k=2)
        self.assertEqual(hits[0]["source"], "tiles.md")
        links = see_also(chunks, k=1)
        self.assertTrue(any(link["source"] == "kiln.md" for link in links))


class UsageTests(unittest.TestCase):
    def test_log_rate_and_manifest(self):
        log = QueryLog(os.path.join(tempfile.mkdtemp(), "queries.sqlite"))
        log.add("potted the basil", 2, "extractive", created_at=1)
        log.add("orbital mechanics", 0, "extractive", created_at=2)
        self.assertEqual(hit_rate(log.recent())["with_hits"], 1)
        terms = term_counts(["potted the basil", "potted tomatoes"])
        self.assertTrue(any(row["term"] == "potted" and row["count"] == 2 for row in terms))
        chunks = chunk_markdown(NOTE_A, "kiln.md")
        manifest = bundle_manifest(chunks)
        self.assertEqual(manifest[0]["chunks"], 1)
        self.assertIn("Kiln", manifest[0]["headings"])
        log.close()


class CompareTests(unittest.TestCase):
    def test_checked_in_cases_pass_lexical_and_hybrid(self):
        summary = compare_retrievers(load_cases(cases_path(ROOT)), load_notes())
        self.assertEqual(summary["lexical"]["failed"], 0)
        self.assertEqual(summary["hybrid"]["failed"], 0)
        self.assertIn("vector", summary)


if __name__ == "__main__":
    unittest.main()
