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
REMOTE_WORDS = {"remote", "work from home", "wfh"}
HYBRID_WORDS = {"hybrid"}
ONSITE_WORDS = {"on-site", "onsite", "on site", "in-office", "in office"}
MASTERS_WORDS = ["master's", "masters", "msc", "m.s.", "mtech"]
PAID_WORDS = {"paid", "stipend", "salary", "compensation", "per hour", "hourly"}
UNPAID_WORDS = {"unpaid", "volunteer"}
PART_TIME_WORDS = {"part-time", "part time"}
INTERN_WORDS = {"intern", "internship", "internships"}
    
def extract_skills(text: str, known_skills: set[str]) -> set[str]:
    text = text.lower()
    found = set()
    for skill in known_skills:
        if has_word(text, skill):
            found.add(skill)
    return found
    
def disqualify_reason(job: Job, job_skills: set[str], user_skills: set[str]) -> str | None:
    text = f"{job.title} {job.location} {job.description}".lower()
    if not mentions_any(text, REMOTE_WORDS | HYBRID_WORDS) and mentions_any(text, ONSITE_WORDS):
        return "onsite only"
    if mentions_any(text, MASTERS_WORDS):
        return "requires masters"
    years = years_required(text)
    if years >= 2:
        return f"requires {years}+ years experience"    
    if job_skills:
        matched = job_skills & {s.lower() for s in user_skills}
        if len(matched) / len(job_skills) < 1 / 3:
            return "too few matching skills"


def score_job(job: Job, job_skills: set[str], user_skills: set[str]) -> ScoredJob:
    score = 0.0
    reasons = []
    user_lower = {s.lower() for s in user_skills}
    matched = job_skills & user_lower
    missing = job_skills - user_lower
    text = f"{job.title} {job.location} {job.description}".lower()
    if mentions_any(text, REMOTE_WORDS):
        score += 30
        reasons.append("remote job (+30) ")
    elif mentions_any(text, HYBRID_WORDS):
        score += 20
        reasons.append("hybrid (+20) ")
    elif mentions_any(text, ONSITE_WORDS):
        score -= 30
        reasons.append("onsite only (-30)")
    if mentions_any(text, UNPAID_WORDS):
        score -= 20
        reasons.append("unpaid (-20)")
    elif mentions_any(text, PAID_WORDS):
        score += 25
        reasons.append("paid (+25)")

    if mentions_any(text, PART_TIME_WORDS):
        score -= 20
        reasons.append("part-time (-20)")

    if not mentions_any(text, INTERN_WORDS):
        score -= 30
        reasons.append("not clearly an internship (-30)")

    if not job_skills:
        score -= 15
        reasons.append("no known skills listed (-15)")
    else:
        skill_points = round(30 * len(matched) / len(job_skills), 1)
        score += skill_points
        reasons.append(f"skills {len(matched)}/{len(job_skills)} (+{skill_points})")
          
    return ScoredJob(
        job=job,
        score=score,
        matched_skills=sorted(matched),
        missing_skills=sorted(missing),
        reasons=reasons,
    )
        

def match_jobs(jobs: list[Job], user_skills: set[str], known_skills: set[str] = KNOWN_SKILLS) -> list[ScoredJob]:
    results: list[ScoredJob] = []
    for job in jobs:
        text = f"{job.title} {job.location} {job.description}".lower()
        job_skills = extract_skills(text, known_skills)
        if isinstance(disqualify_reason(job, job_skills, user_skills), str): continue
        else:
            results.append(score_job(job, job_skills, user_skills))
    results.sort(key=lambda r: r.score, reverse=True)
    return results

def has_word(text: str, word: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text) is not None

def mentions_any(text: str, words: list[str]) -> bool:
    return any(has_word(text, w) for w in words)

def years_required(text: str) -> int:
    nums = [int(n) for n in re.findall(r"(\d+)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience", text)]
    return max(nums, default=0)