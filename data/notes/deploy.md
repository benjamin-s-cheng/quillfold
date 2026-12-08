# Box

The notes bot runs on the small machine in the shop, not on a laptop that sleeps.
Indexer writes `var/chunks.sqlite`. Retriever and catalog open that same file with WAL.

# Restart

`scripts/up.py` waits on `/health` before it prints the gateway URL.
If the catalog sync runs while a chat is mid-question, the question uses whatever chunks were loaded at the start of the turn.

# Keys

`OPENAI_API_KEY` is optional. The shop box usually does not have it set.
Logs should never include the key. The process environment is enough.
