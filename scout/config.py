from pathlib import Path
import json

SKILLS_PATH = Path.home() / ".config" / "scout" / "skills.json"
BOARDS_PATH = Path.home() / ".config" / "scout" / "boards.json"
EMAIL_PATH = Path.home() / ".config" / "scout" / "email.json"
DEFAULT_BOARDS: list[tuple[str, str, str]] = [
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
VALID_SOURCES = {"greenhouse", "lever"}

def load_skills(path: Path = SKILLS_PATH) -> set[str]:
    if not path.exists():
        return set()
        
    with path.open() as f:
        data = json.load(f)
        
    return {s.strip().lower() for s in data if s.strip()}

def save_skills(skills: set[str], path: Path = SKILLS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(skills), indent=2))
    
    
def add_skill(skill: str, path: Path = SKILLS_PATH) -> set[str]:
    skill = skill.strip().lower()
    if not skill:
        return load_skills(path)
    skills = load_skills(path)
    skills.add(skill)
    save_skills(skills, path)
    return skills    
    
def remove_skill(skill: str, path: Path = SKILLS_PATH) -> set[str]:
    cleaned = skill.strip().lower()
    if not cleaned:
        return load_skills(path)
    skills = load_skills(path)
    skills.discard(cleaned)
    save_skills(skills, path)
    return skills

def load_boards(path: Path = BOARDS_PATH) -> list[tuple[str, str, str]]:
    if not path.exists():
        return list(DEFAULT_BOARDS)
    with path.open() as f:
        data = json.load(f)
    boards: list[tuple[str, str, str]] = []
    for item in data:
        source = str(item.get("source", "")).strip().lower()
        token = str(item.get("token", "")).strip()
        company = str(item.get("company", "")).strip()
        if source and token and company:
            boards.append((source, token, company))
    return boards

def save_boards(boards: list[tuple[str, str, str]], path: Path = BOARDS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [
        {"source": source, "token": token, "company": company}
        for source, token, company in boards
    ]
    path.write_text(json.dumps(payload, indent=2))
    
def add_board(source: str, token: str, company: str | None = None, path: Path = BOARDS_PATH):
    source = source.strip().lower()
    token = token.strip()
    company_name = (company or token).strip()
    if source not in VALID_SOURCES:
        raise ValueError(f"Invalid source '{source}'. Must be one of: {', '.join(sorted(VALID_SOURCES))}")
    if not token:
        return load_boards(path)
    boards = load_boards(path)
    for i, (existing_source, existing_token, _) in enumerate(boards):
        if existing_source == source and existing_token.lower() == token.lower():
            boards[i] = (source, token, company_name)
            save_boards(boards, path)
            return boards
    boards.append((source, token, company_name))
    save_boards(boards, path)
    return boards

def remove_board(target: str, path: Path = BOARDS_PATH) -> list[tuple[str, str, str]]:
    cleaned = target.strip().lower()
    if not cleaned:
        return load_boards(path)
    boards = load_boards(path)
    updated = [
        (source, token, company)
        for source, token, company in boards
        if token.lower() != cleaned and company.lower() != cleaned
    ]
    save_boards(updated, path)
    return updated

def load_email_config(path: Path = EMAIL_PATH) -> dict[str, bool]:
    if not path.exists():
        return {"enabled": False, "verified": False}
    with path.open() as f:
        data = json.load(f)
    return {
        "enabled": bool(data.get("enabled", False)),
        "verified": bool(data.get("verified", False)),
    }


def save_email_config(config: dict[str, bool], path: Path = EMAIL_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2))
