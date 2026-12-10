# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`.

Serve the feed (stdlib, no extra packages):

```
python -m jobfeed.server
```

Open http://127.0.0.1:8000/jobs?city=Pune&q=analyst in a browser for the fresher list. The same URL returns JSON to clients that do not ask for HTML. `fresher_only=false` includes senior posts. See `NOTES.md`.
