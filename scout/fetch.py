from dataclasses import dataclass
import requests
import sys

@dataclass
class Job:
    title: str
    company: str
    location: str
    url: str
    
HEADERS = {"User-Agent": "scout/0.1 (CS student learning project)"}
TIMEOUT = 20

def fetch_greenhouse(board_token: str, company: str) -> list[Job]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
    data = fetch_json(url, company)
    if data is None: return []
    if not isinstance(data, dict): return []
    jobs: list[Job] = []
    for posting in data.get("jobs", []):
        jobs.append(Job(
            title = posting["title"],
            company = company,
            location = (posting.get("location") or {}).get("name", ""),
            url = posting["absolute_url"]
        ))
    return jobs
        

def fetch_lever(board_token: str, company: str) -> list[Job]:
    url = f"https://api.lever.co/v0/postings/{board_token}?mode=json"
    data = fetch_json(url, company)
    if data is None: return []
    if not isinstance(data, list): return []
    jobs: list[Job] = []
    for posting in data:
        jobs.append(Job(
            title = posting["text"],
            company = company,
            location = (posting.get("categories") or {}).get("location", ""),
            url = posting["hostedUrl"]
        ))
    return jobs
        

def fetch_json(url: str, company: str) -> dict | list | None:
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.RequestException as exc:
        print(f"Warning: failed to fetch {company}: {exc}", file=sys.stderr)
        return None
    except ValueError as exc:
        print(f"Warning: failed to fetch {company}: {exc}", file=sys.stderr)
        return None