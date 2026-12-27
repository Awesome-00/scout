from pathlib import Path
import json

SKILLS_PATH = Path.home() / ".config" / "scout" / "skills.json"
DEFAULT_SKILLS = {"python", "git", "linux", "sql"}

def load_skills(path: Path = SKILLS_PATH) -> set[str]:
    if not path.exists():
        return set(DEFAULT_SKILLS)
        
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