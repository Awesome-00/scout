from .fetch import Job, fetch_greenhouse, fetch_lever
from .match import ScoredJob, match_jobs
import argparse
import sys

DEFAULT_SKILLS = {"python", "git", "linux", "sql"}
BOARDS: list[tuple[str, str, str]] = [
    ("greenhouse", "opensesame", "OpenSesame"),
    ("greenhouse", "truefoundry", "TrueFoundry"),
    ("greenhouse", "ritual", "Ritual"),
    ("greenhouse", "brave", "Brave"),
    ("greenhouse", "securitize", "Securitize"),
    ("greenhouse", "sezzle", "Sezzle"),
    ("lever", "jobgether", "Jobgether"),
    ("lever", "meesho", "Meesho"),
    ("lever", "palantir", "Palantir"),
    ("lever", "zoox", "Zoox"),
    ("lever", "binance", "Binance"),
]

def fetch_all_jobs(boards: list[tuple[str, str, str]]) -> list[Job]:
    jobs: list[Job] = []
    for source, token, company in boards:
        if source == "greenhouse":
            jobs.extend(fetch_greenhouse(token, company))
        elif source == "lever":
            jobs.extend(fetch_lever(token, company))
        else:
            print(f"unknown source: {source}", file=sys.stderr)
    return jobs

def print_results(results: list[ScoredJob], top: int) -> None:
    if not results:
        print("No matching jobs found")
        return
    for rank, sj in enumerate(results[:top], start=1):
        job = sj.job
        print(f"#{rank}  {job.title}  (score {sj.score:.1f})")
        print(f"    {job.company} | {job.location or 'location unknown'}")
        print(f"    matched: {', '.join(sj.matched_skills) or 'none'}")
        print(f"    missing: {', '.join(sj.missing_skills) or 'none'}")
        for reason in sj.reasons:
            print(f"    - {reason}")
        print(f"    {job.url}")
        print()
        
def main() -> None:
    parser = argparse.ArgumentParser(description="Find internships that match your skills.")
    parser.add_argument("--top", type=int, default=15, help="how many matches to show (default: 15)")
    args = parser.parse_args()
    jobs = fetch_all_jobs(BOARDS)
    results = match_jobs(jobs, DEFAULT_SKILLS)
    print_results(results, args.top)
    
if __name__ == "__main__":
    main()
