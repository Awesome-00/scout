from .config import (
    add_skill,
    load_skills,
    remove_skill,
    add_board,
    load_boards,
    remove_board,
    load_email_config,
    save_email_config,
)
from .fetch import Job, fetch_greenhouse, fetch_lever
from .match import KNOWN_SKILLS, ScoredJob, match_jobs
from .store import filter_new_jobs, mark_seen
from .notify import format_digest, send_email
import argparse
import sys

def fetch_all_jobs(boards: list[tuple[str, str, str]]) -> list[Job]:
    jobs: list[Job] = []
    for source, token, company in boards:
        if source == "greenhouse":
            print(f"Fetching {company}", file=sys.stderr)
            jobs.extend(fetch_greenhouse(token, company))
        elif source == "lever":
            print(f"Fetching {company}", file=sys.stderr)
            jobs.extend(fetch_lever(token, company))
        else:
            print(f"unknown source: {source}", file=sys.stderr)
    return jobs

def print_digest(digest: str) -> None:
    if not digest:
        print("No matching jobs found")
        return
    print(digest)


def ensure_email_verified(email_cfg: dict[str, bool], enable: bool = False) -> dict[str, bool]:
    if not email_cfg["verified"]:
        try:
            send_email(
                "Scout test email",
                "Your Scout email notifications are working!",
            )
        except Exception as exc:
            print(f"Failed to send test email: {exc}", file=sys.stderr)
            sys.exit(1)
        email_cfg["verified"] = True
        if enable:
            email_cfg["enabled"] = True
        save_email_config(email_cfg)
        print("Test email sent.", file=sys.stderr)
    elif enable and not email_cfg["enabled"]:
        email_cfg["enabled"] = True
        save_email_config(email_cfg)
    return email_cfg


def toggle_email(email_cfg: dict[str, bool]) -> dict[str, bool]:
    if email_cfg["enabled"]:
        email_cfg["enabled"] = False
        save_email_config(email_cfg)
        print("Email notifications are now disabled.")
    else:
        ensure_email_verified(email_cfg, enable=True)
        print("Email notifications are now enabled.")
    return email_cfg


def _positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return parsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Find internships that match your skills.")
    parser.add_argument(
        "--mail",
        action="store_true",
        help="Toggle email notifications on or off (sends a one-time test email on first enable).",
    )
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="Fetch and match internships.")
    run_parser.add_argument(
        "--top",
        type=_positive_int,
        default=15,
        help="how many matches to show (default: 15)",
    )

    subparsers.add_parser("skills", help="List your saved skills.")

    add_parser = subparsers.add_parser("add-skill", help="Add one or more skills to your config.")
    add_parser.add_argument("skills", nargs="+", help="Skill name(s) to add")

    rm_parser = subparsers.add_parser("remove-skill", help="Remove one or more skills from your config.")
    rm_parser.add_argument("skills", nargs="+", help="Skill name(s) to remove")
    
    subparsers.add_parser("boards", help="List your configured company boards.")
    
    add_board_parser = subparsers.add_parser("add-board", help="Add a company board to your config.")
    add_board_parser.add_argument("source", choices=["greenhouse", "lever"], help="Job board provider")
    
    add_board_parser.add_argument("token", help="Board token/slug")
    add_board_parser.add_argument("company", nargs="?", help="Display name (defaults to token)")
    
    rm_board_parser = subparsers.add_parser("remove-board", help="Remove a company board from your config.")
    rm_board_parser.add_argument("target", help="Board token or company name to remove")

    args = parser.parse_args()

    if args.mail:
        email_cfg = load_email_config()
        toggle_email(email_cfg)
        if args.command is None:
            return

    if args.command is None:
        parser.error("the following arguments are required: command")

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
        digest = format_digest(results, args.top)
        print_digest(digest)

        email_cfg = load_email_config()
        if email_cfg["enabled"]:
            ensure_email_verified(email_cfg)

            if digest:
                subject = f"Scout: {len(results)} new internship match{'es' if len(results) != 1 else ''}"
                try:
                    send_email(subject, digest)
                    print(f"Email sent ({len(results)} matches).", file=sys.stderr)
                except Exception as exc:
                    print(f"Failed to send email: {exc}", file=sys.stderr)
                    sys.exit(1)

        mark_seen(new_jobs)

    elif args.command == "skills":
        user_skills = load_skills()
        if not user_skills:
            print ("No skills saved yet. Add one with: scout add-skill <skill>")
        for skill in sorted(load_skills()):
            print(skill)

    elif args.command == "add-skill":
        for skill in args.skills:
            updated = add_skill(skill)
        print(f"Skills ({len(updated)}): {', '.join(sorted(updated))}")

    elif args.command == "remove-skill":
        for skill in args.skills:
            updated = remove_skill(skill)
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