import sqlite3
from contextlib import closing
from pathlib import Path
from .fetch import Job

DB_PATH = Path.home() / ".local" / "share" / "scout" / "scout.db"


def init_db(path: Path = DB_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS seen_jobs (
                url TEXT PRIMARY KEY,
                title TEXT,
                company TEXT,
                seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def filter_new_jobs(jobs: list[Job], path: Path = DB_PATH) -> list[Job]:
    if not jobs:
        return []
    init_db(path)
    with closing(sqlite3.connect(path)) as conn:
        urls = conn.execute("SELECT url FROM seen_jobs").fetchall()
        seen_urls = {url[0] for url in urls}
    new_jobs = []
    for job in jobs:
        url = job.url
        if url not in seen_urls:
            new_jobs.append(job)
            seen_urls.add(url)
    return new_jobs

def mark_seen(jobs: list[Job], path: Path = DB_PATH) -> None:
    if not jobs:
        return
    init_db(path)
    with closing(sqlite3.connect(path)) as conn:
        conn.executemany(
            """
            INSERT OR IGNORE INTO seen_jobs (url, title, company)
            VALUES (?, ?, ?)
            """,
            [(job.url, job.title, job.company) for job in jobs]
        )
        conn.commit()