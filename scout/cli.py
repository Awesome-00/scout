from .config import add_skill, load_skills, remove_skill, add_board, load_boards, remove_board
from .fetch import Job, fetch_greenhouse, fetch_lever
from .match import KNOWN_SKILLS, ScoredJob, match_jobs
from .store import filter_new_jobs, mark_seen
import argparse
import sys

def fetch_all_jobs(boards: list[tuple[str, str, str]]) -> list[Job]:
    jobs: list[Job] = []
    for source, token, company in boards:
        if source == "greenhouse":
            print(f"Fetching {company}", file=sys.stderr)
            jobs.extend(fetch_greenhouse(token, company))
        elif source == "lever":
            jobs.extend(fetch_lever(token, company))
            print(f"Fetching {company}", file=sys.stderr)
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
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Fetch and match internships.")
    run_parser.add_argument("--top", type=int, default=15, help="how many matches to show (default: 15)")

    subparsers.add_parser("skills", help="List your saved skills.")

    add_parser = subparsers.add_parser("add-skill", help="Add a skill to your config.")
    add_parser.add_argument("skill", help="Skill name to add")

    rm_parser = subparsers.add_parser("remove-skill", help="Remove a skill from your config.")
    rm_parser.add_argument("skill", help="Skill name to remove")
    
    subparsers.add_parser("boards", help="List your configured company boards.")
    
    add_board_parser = subparsers.add_parser("add-board", help="Add a company board to your config.")
    add_board_parser.add_argument("source", choices=["greenhouse", "lever"], help="Job board provider")
    
    add_board_parser.add_argument("token", help="Board token/slug")
    add_board_parser.add_argument("company", nargs="?", help="Display name (defaults to token)")
    
    rm_board_parser = subparsers.add_parser("remove-board", help="Remove a company board from your config.")
    rm_board_parser.add_argument("target", help="Board token or company name to remove")

    args = parser.parse_args()

    if args.command == "run":
        user_skills = load_skills()
        if not user_skills: 
            print ("No skills saved yet. Add one first: scout add-skill <skill>")
            return
        boards = load_boards()
        if not boards:
            print("No boards configured. Add one first: scout add-board <source> <token> [company]")
            return
        jobs = fetch_all_jobs(boards)
        new_jobs = filter_new_jobs(jobs)
        results = match_jobs(new_jobs, user_skills, known_skills=KNOWN_SKILLS | user_skills)
        print_results(results, args.top)
        mark_seen(new_jobs)

    elif args.command == "skills":
        user_skills = load_skills()
        if not user_skills:
            print ("No skills saved yet. Add one with: scout add-skill <skill>")
        for skill in sorted(load_skills()):
            print(skill)

    elif args.command == "add-skill":
        updated = add_skill(args.skill)
        print(f"Skills ({len(updated)}): {', '.join(sorted(updated))}")

    elif args.command == "remove-skill":
        updated = remove_skill(args.skill)
        print(f"Skills ({len(updated)}): {', '.join(sorted(updated))}")
        
    elif args.command == "boards":
        boards = load_boards()
        if not boards:
            print("No boards configured. Add one with: scout add-board <source> <token> [company]")
        for source, token, company in boards:
            print(f"{source}: {company} ({token})")
            
    elif args.command == "add-board":
        updated = add_board(args.source, args.token, args.company)
        print(f"Boards ({len(updated)}): {', '.join(company for _, _, company in updated)}")
        
    elif args.command == "remove-board":
        updated = remove_board(args.target)
        print(f"Boards ({len(updated)}): {', '.join(company for _, _, company in updated)}")

if __name__ == "__main__":
    main()