# scout

Python CLI that pulls internship postings from Greenhouse and Lever, filters by keyword, and emails a daily digest.

**Status:** v0, work in progress. Fetching works, matching is next.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Roadmap

- v0: fetch from Greenhouse/Lever, keyword filter
- v1: config, SQLite, dedupe, cron email digest, tests
- v2: scoring
- v3: Docker, CI/CD, Pi deploy