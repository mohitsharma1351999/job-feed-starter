# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`.

Serve the feed (stdlib, no extra packages):

```
python -m jobfeed.server
```

`GET /jobs?city=Pune&q=analyst` returns JSON, newest first. `fresher_only=false` includes senior posts. See `NOTES.md`.
