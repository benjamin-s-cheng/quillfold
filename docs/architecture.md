# quillfold layout

The first cut was four processes and a lexical ranker. The rest grew because the notes pile did.

```
notes on disk
    -> catalog        what changed, by sha256
    -> indexer        heading chunks into sqlite
    -> retriever      token overlap
    -> embed side     hashing vectors, hybrid fuse
    -> chat           extractive, or a model if a key is set
    -> sessions       multi-turn rewrite, pack budget, grounding check
    -> gateway        one-shot /ask
```

Ports when everything is up:

| process | port | role |
| --- | --- | --- |
| gateway | 8100 | `/ask` |
| indexer | 8101 | reindex |
| retriever | 8102 | lexical search |
| chat | 8103 | draft from hits |
| sessions | 8104 | multi-turn and feedback |
| catalog | 8105 | incremental sync |

`python -m quillfold.cli` still does the one-shot path. `hybrid`, `eval`, and `sync` are the later commands.

Tables, all sqlite under `var/`:

- `chunks` — the retrieval corpus
- `documents` — last digest per note
- `misses` — questions with no source
- `sessions`, `turns`, `feedback` — the chat log

I did not put a vector database in here. `indexlib.embed` is a hashing trick so I can compare it with overlap on the same chunks. If it loses on `data/eval/questions.json`, I keep overlap.
