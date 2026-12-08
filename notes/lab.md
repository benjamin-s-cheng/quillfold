# 18 Mar 2026

Fixed-size windows kept cutting the watering note in half. Search for "basil" returned the feed section because the word count happened to line up. Heading chunks are dull and they work.

# 2 Apr 2026

Left the model call behind an env var. If the key is missing, chat quotes the note. I would rather re-read a sentence than get a smooth paragraph that invented a date.

# 9 May 2026

Indexer and retriever share one sqlite file. Turned WAL on after the retriever threw "database is locked" the first morning I ran both. Gateway still sometimes asks before the first index finishes. `scripts/up.py` waits on `/health` now.
