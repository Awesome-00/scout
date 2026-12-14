from dataclasses import dataclass, field
from .fetch import Job
import re

@dataclass
class ScoredJob:
    job: Job
    score: float
    matched_skills: list = field(default_factory=list)
    missing_skills: list = field(default_factory=list)
    reasons: list = field(default_factory=list)

KNOWN_SKILLS = {"python", "c++", "linux", "sql", "docker", "git"}
REMOTE_WORDS = {"remote", "hybrid", "work from home", "wfh"}
ONSITE_WORDS = {"on-site", "onsite", "on site", "in-office", "in office"}
MASTERS_WORDS = ["master's", "masters", "msc", "m.s.", "mtech"]
    
def extract_skills(text: str, known_skills: set[str]) -> set[str]:
    text = text.lower()
    found = set()
    for skill in known_skills:
        if has_word(text, skill):
            found.add(skill)
    return found
    
def disqualify_reason(job: Job, job_skills: set[str], user_skills: set[str]) -> str | None:
    text = f"{job.title} {job.location} {job.description}".lower()
    if not mentions_any(text, REMOTE_WORDS) and mentions_any(text, ONSITE_WORDS):
        return "onsite only"
    if mentions_any(text, MASTERS_WORDS):
        return "requires masters"
    years = years_required(text)
    if years >= 2:
        return f"requires {years}+ years experience"    
    len(matched) / len(job_skills)
    if job_skills:
        matched = job_skills & {s.lower() for s in user_skills}
    if len(matched) / len(job_skills) < 1 / 3:
        return "too few matching skills"


def score_job(job: Job, job_skills: set[str], user_skills: set[str]) -> ScoredJob:
    pass

def match_jobs(jobs: list[Job], user_skills: set[str], known_skills: set[str] = KNOWN_SKILLS) -> list[ScoredJob]:
    pass


def has_word(text: str, word: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text) is not None

def mentions_any(text: str, words: list[str]) -> bool:
    return any(has_word(text, w) for w in words)

def years_required(text: str) -> int:
    nums = [int(n) for n in re.findall(r"(\d+)\s*\+?\s*(?:years?|yrs?)", text)]
    return max(nums, default=0)