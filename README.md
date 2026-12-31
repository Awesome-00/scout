# scout

Python CLI that pulls internship postings from Greenhouse and Lever, scores and ranks them against your saved skills, and lets you manage your skills and company boards from the command line.

## Setup

Recommended (isolated install, works globally without activating a venv):

```bash
pipx install .
```

For local development (edits take effect immediately):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Then run commands directly (`scout run`, `scout add-skill python`, etc.).

To update after pulling new changes:

```bash
git pull
pipx install --force .   # or: .venv/bin/pip install .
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
scout run --email
```

Seen jobs are stored in `~/.local/share/scout/scout.db` so you only get new postings on subsequent runs.

### Email Notifications

Set your SMTP credentials as environment variables (for Gmail, use a 16-character App Password):

```bash
export SCOUT_EMAIL="you@gmail.com"
export SCOUT_EMAIL_PASSWORD="your-app-password"

# Optional (defaults to Gmail over STARTTLS)
export SCOUT_SMTP_HOST="smtp.gmail.com"
export SCOUT_SMTP_PORT="587"
```

Enable email digests and send a one-time verification email:

```bash
scout --mail
```

Once verified, `scout run` automatically emails new matches (saved in `~/.config/scout/email.json`). No email is sent when there are no new matches, and if sending fails, those jobs are not marked as seen so the next run retries them.

### Tests

```bash
python -m unittest discover -s tests -v
```

## Project Structure

```text
scout/
├── .env.example
├── pyproject.toml
├── README.md
├── scout/
│   ├── __init__.py
│   ├── cli.py      # CLI entrypoint and subcommands
│   ├── config.py   # skills.json, boards.json, and email.json persistence
│   ├── fetch.py    # Greenhouse and Lever API fetchers
│   ├── match.py    # Skill extraction, matching, and scoring
│   ├── notify.py   # Digest formatting and SMTP email sender
│   └── store.py    # SQLite seen-jobs deduplication
└── tests/
    └── test_notify.py
```

## Roadmap

- **Done:** Greenhouse/Lever fetching, skill matching & scoring, `skills.json` & `boards.json` CLI management, SQLite deduplication, email digest notifications, unit tests, CI
- **Next:** Pi deploy / scheduling templates
