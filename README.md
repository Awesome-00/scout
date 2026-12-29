# scout

Python CLI that pulls internship postings from Greenhouse and Lever, scores and ranks them against your saved skills, and lets you manage your skills and company boards from the command line.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

### Skills

```bash
scout add-skill python
scout remove-skill python
scout skills
```

Skills are stored in `~/.config/scout/skills.json`.

### Company Boards

```bash
scout boards
scout add-board greenhouse stripe Stripe
scout remove-board stripe
```

Boards are stored in `~/.config/scout/boards.json` (defaults to a built-in list of Greenhouse and Lever boards if the file doesn't exist yet).

### Run Matching

```bash
scout run
scout run --top 10
```

## Project Structure

```text
scout/
├── pyproject.toml
├── README.md
└── scout/
    ├── __init__.py
    ├── cli.py      # CLI entrypoint and subcommands
    ├── config.py   # skills.json and boards.json persistence
    ├── fetch.py    # Greenhouse and Lever API fetchers
    └── match.py    # Skill extraction, matching, and scoring
```

## Roadmap

- **Done:** Greenhouse/Lever fetching, skill matching & scoring, `skills.json` & `boards.json` CLI management
- **Next:** SQLite storage, deduplication, cron email digest, tests
- **Later:** Docker, CI/CD, Pi deploy
