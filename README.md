# quillfold

A chat box over my own markdown notes. I got tired of guessing which file had the basil date.

Four processes, one sqlite file:

```
gateway :8100  ->  retriever :8102  ->  var/chunks.sqlite
               ->  chat :8103
indexer :8101  writes the same file
```

The indexer splits notes on headings. The retriever scores token overlap. Chat either asks a model (only if `OPENAI_API_KEY` is set) or returns the best matching sentences. I use the extractive path on this machine most days.

## Run it as one process

```powershell
python -m quillfold.cli index
python -m quillfold.cli ask "potted the basil"
```

## Run the services

```powershell
python scripts/up.py
```

```powershell
curl -s http://127.0.0.1:8100/ask -H "Content-Type: application/json" -d "{\"question\": \"morning watering for tomatoes\"}"
```

`python -m quillfold.cli` also runs `sync`, `hybrid`, `eval`, and `report`. Layout is in `docs/architecture.md`.

Python 3.10+, standard library only.

## Framework modules

A FastAPI app lives in `framework_app` next to the stdlib services. Run it with `uvicorn framework_app.main:app` after installing `requirements.txt`. Each router validates a command, applies the refusal policy, and keeps rows in memory.
