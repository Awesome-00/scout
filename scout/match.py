from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import lru_cache
import re
from .fetch import Job

@dataclass
class ScoredJob:
    job: Job
    score: float
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)

KNOWN_SKILLS = {
    # Languages
    "python", "c++", "c#", "objective-c", "java", "javascript", "typescript",
    "golang", "rust", "ruby", "php", "swift", "kotlin", "scala", "dart",
    "bash", "sql",
    # Frontend
    "react", "react native", "next.js", "vue", "angular", "svelte",
    "html", "css", "tailwind", "redux",
    # Backend & APIs
    "node.js", "express", "nestjs", "django", "flask", "fastapi",
    "spring boot", "rails", "laravel", ".net", "asp.net",
    "rest api", "openapi", "graphql", "grpc", "microservices",
    "kafka", "rabbitmq",
    # Databases & Warehouses
    "mysql", "postgres", "mongodb", "redis", "elasticsearch", "sqlite",
    "dynamodb", "cassandra", "snowflake", "bigquery", "clickhouse",
    # Cloud & DevOps
    "linux", "docker", "kubernetes", "helm", "aws", "gcp", "azure",
    "terraform", "ansible", "nginx", "git", "github", "gitlab", "bitbucket",
    "github actions", "jenkins", "ci/cd",
    "prometheus", "grafana", "datadog", "sentry", "splunk",
    # Testing & Collaboration
    "pytest", "jest", "cypress", "playwright", "selenium", "junit",
    "jira", "agile",
    # Data & ML
    "pandas", "numpy", "scipy", "matplotlib", "polars",
    "pytorch", "tensorflow", "scikit-learn", "cuda",
    "spark", "airflow", "dbt", "mlflow", "langchain", "llm", "huggingface",
    # Mobile
    "android", "ios", "flutter",
}

SKILL_ALIASES: dict[str, str] = {
    "go": "golang",
    "nodejs": "node.js",
    "nextjs": "next.js",
    "postgresql": "postgres",
    "postgres sql": "postgres",
    "mongo": "mongodb",
    "k8s": "kubernetes",
    "cicd": "ci/cd",
    "ci-cd": "ci/cd",
    "dotnet": ".net",
    "aspnet": "asp.net",
    "spring framework": "spring boot",
    "springframework": "spring boot",
    "tailwind css": "tailwind",
    "tailwindcss": "tailwind",
    "rest apis": "rest api",
    "restful": "rest api",
    "restful api": "rest api",
    "restful apis": "rest api",
    "sklearn": "scikit-learn",
    "apache spark": "spark",
    "llms": "llm",
    "hugging face": "huggingface",
    "github action": "github actions",
    "react.js": "react",
    "reactjs": "react",
    "vue.js": "vue",
    "vuejs": "vue",
    "express.js": "express",
    "expressjs": "express",
    "nest.js": "nestjs",
}

# Skills that collide with common English words if matched directly in lowercase prose.
_ALIAS_SKIP_IN_TEXT = {"go"}

REMOTE_WORDS = {"remote", "work from home", "wfh"}
HYBRID_WORDS = {"hybrid"}
ONSITE_WORDS = {"on-site", "onsite", "on site", "in-office", "in office"}
PAID_WORDS = {"paid", "stipend", "salary", "compensation", "per hour", "hourly"}
UNPAID_WORDS = {"unpaid", "volunteer"}
PART_TIME_WORDS = {"part-time", "part time"}
INTERN_WORDS = {"intern", "internship", "internships", "co-op", "coop", "apprentice", "apprenticeship"}

SKILL_MAX_POINTS = 60.0
SKILL_SMOOTHING = 2.0

_NEGATED_REMOTE_RE = re.compile(
    r"\b(?:not|no|never|non|without)[-\s]+(?:a\s+|an\s+|the\s+)?(?:remote|work from home|wfh)\b"
    r"|\bremote\s+(?:work|option|role|roles|position|positions)?\s*(?:is\s+|are\s+)?(?:not\s+available|unavailable|not\s+offered|not\s+permitted)\b"
    r"|\bremote\s+(?:teams?|team\s+members?|colleagues?|debugging|sensing|control|desktop|access|monitoring|troubleshooting|execution|servers?)\b"
)
_NEGATED_ONSITE_RE = re.compile(
    r"\b(?:not|no|never|without)\s+(?:an?\s+)?(?:on-site|onsite|on site|in-office|in office)\b"
    r"|\b(?:annual|quarterly|yearly|team|company|optional)\s+(?:on-site|onsite|on site)s?\b"
)
_NEGATED_UNPAID_RE = re.compile(
    r"\b(?:not|no|never)\s+(?:an?\s+)?(?:unpaid|volunteer)\b"
)
_NON_COMP_PAID_RE = re.compile(
    r"\bpaid\s+(?:time\s+off|pto|holidays?|leave|vacation|sick(?:\s+leave|\s+days?)?|parental(?:\s+leave)?|family(?:\s+leave)?|bereavement|time\s+away)\b"
)
_IGNORED_PART_TIME_RE = re.compile(
    r"\b(?:not|no)\s+(?:a\s+)?(?:part-time|part time)\b"
    r"|\bfull[- ]time\s+(?:or|and|/)\s+part[- ]time\b"
    r"|\bpart[- ]time\s+(?:or|and|/)\s+full[- ]time\b"
)
_NON_INTERN_DESC_RE = re.compile(
    r"\b(?:not|no|never)\s+(?:an?\s+)?(?:intern|internship|co-op|coop|apprentice(?:ship)?)\b"
    r"|\b(?:mentor|mentoring|manage|managing|supervise|supervising|lead|leading|guide|guiding|coach|coaching|former|ex[- ])\s+"
    r"(?:our\s+|the\s+|summer\s+|winter\s+|fall\s+|spring\s+|engineering\s+|software\s+|product\s+|data\s+)*"
    r"(?:interns?|internships?|co-ops?|coops?|apprentices?)\b"
)
_MASTERS_TERM = r"(?:master'?s|masters|msc|m\.s\.(?![\w.])|mtech)"
_MASTERS_REQUIRED_RE = re.compile(
    rf"(?<![\w.])(?:requires?|requiring|must\s+(?:hold|have|possess|be\s+pursuing|be\s+enrolled\s+in)|only\s+open\s+to)"
    rf"\s+(?:a\s+|an\s+)?{_MASTERS_TERM}(?!\w)"
    rf"|(?<![\w.]){_MASTERS_TERM}(?:\s+(?:degree|students?|candidates?))?\s+(?:is\s+)?(?:required|only|mandatory)(?!\w)"
)
_BACHELORS_OR_MASTERS_RE = re.compile(
    rf"(?<![\w.])(?:bachelor'?s|bachelors|undergrad(?:uate)?|b\.s\.|bsc|b\.tech|btech)\s*(?:/|or|and|,)\s*(?:a\s+|an\s+)?{_MASTERS_TERM}(?![\w.])"
)
_YEARS_EXPERIENCE_RE = re.compile(
    r"(?:(?<!\d)(\d+)\s*[-–]\s*)?(?<!\d)(\d+)\s*\+?\s*(?:years?|yrs?)'?s?\s+(?:of\s+)?(?:[a-z-]+\s+){0,2}?experience\b"
)
_NON_REQ_YEARS_BEFORE_RE = re.compile(
    r"(?:\b(?:no|not|without|never|founded\s+by|built\s+by|led\s+by)\b"
    r"|\b(?:engineers?|founders?|team|leaders?|mentors?|veterans?|leadership|staff|executives?)\s+(?:with|has|have|bring|bringing))\s*$"
)
_NON_REQ_YEARS_AFTER_RE = re.compile(
    r"^\s*(?:is\s+)?(?:not\s+required|unnecessary|optional|preferred|a\s+plus|bonus)\b"
)


def canonicalize_skill(skill: str) -> str:
    cleaned = skill.strip().lower()
    return SKILL_ALIASES.get(cleaned, cleaned)


def canonicalize_skills(skills: Iterable[str]) -> set[str]:
    result = set()
    for skill in skills:
        canon = canonicalize_skill(skill)
        if canon:
            result.add(canon)
    return result


@lru_cache(maxsize=None)
def _compile_word_pattern(word: str) -> re.Pattern[str]:
    w = word.strip().lower()
    escaped = re.escape(w)
    if w == "c++":
        return re.compile(r"(?<![\w.])c\+\+(?:\d{2})?(?!\w)")
    if w.startswith("."):
        return re.compile(rf"(?<![\w.]){escaped}(?!\w)")
    if w.endswith("."):
        return re.compile(rf"(?<![\w.]){escaped}(?![\w.])")
    return re.compile(rf"(?<![\w.]){escaped}(?!\w)")


def _build_search_terms(known_skills: Iterable[str]) -> list[tuple[str, str]]:
    canon_known = canonicalize_skills(known_skills)
    terms: dict[str, str] = {}
    for skill in canon_known:
        terms[skill] = skill
    for alias, canon in SKILL_ALIASES.items():
        if alias in _ALIAS_SKIP_IN_TEXT:
            continue
        if canon in canon_known:
            terms[alias] = canon
    # Match longer phrases first so masking prevents sub-phrase double-counting
    # (e.g., "react native" should not also count as "react").
    return sorted(terms.items(), key=lambda item: (-len(item[0]), item[0]))


def _combined_text(job: Job) -> str:
    return f"{job.title} {job.location} {job.description}".lower()


def extract_skills(text: str, known_skills: Iterable[str]) -> set[str]:
    remaining = text.lower()
    found: set[str] = set()
    for term, canonical in _build_search_terms(known_skills):
        pattern = _compile_word_pattern(term)
        if pattern.search(remaining):
            found.add(canonical)
            if " " in term or "." in term or "/" in term or "+" in term:
                remaining = pattern.sub(" ", remaining)
    return found


def _mentions_masters_required(text: str) -> bool:
    cleaned = _BACHELORS_OR_MASTERS_RE.sub(" ", text)
    return _MASTERS_REQUIRED_RE.search(cleaned) is not None


def _is_internship(job: Job) -> bool:
    if mentions_any(job.title.lower(), INTERN_WORDS):
        return True
    cleaned_desc = _NON_INTERN_DESC_RE.sub(" ", job.description.lower())
    return mentions_any(cleaned_desc, INTERN_WORDS)


def disqualify_reason(
    job: Job,
    job_skills: set[str],
    user_skills: Iterable[str],
    *,
    text: str | None = None,
) -> str | None:
    if text is None:
        text = _combined_text(job)
    if not _is_internship(job):
        return "not an internship"
    remote_clean = _NEGATED_REMOTE_RE.sub(" ", text)
    onsite_clean = _NEGATED_ONSITE_RE.sub(" ", text)
    if not mentions_any(remote_clean, REMOTE_WORDS | HYBRID_WORDS) and mentions_any(onsite_clean, ONSITE_WORDS):
        return "onsite only"
    if _mentions_masters_required(text):
        return "requires masters"
    years = years_required(text)
    if years >= 2:
        return f"requires {years}+ years experience"
    if job_skills:
        user_canon = canonicalize_skills(user_skills)
        matched = job_skills & user_canon
        if len(matched) / len(job_skills) < 1 / 3:
            return "too few matching skills"
    return None


def score_job(
    job: Job,
    job_skills: set[str],
    user_skills: Iterable[str],
    *,
    text: str | None = None,
) -> ScoredJob:
    score = 0.0
    reasons: list[str] = []
    user_canon = canonicalize_skills(user_skills)
    matched = job_skills & user_canon
    missing = job_skills - user_canon
    if text is None:
        text = _combined_text(job)

    remote_clean = _NEGATED_REMOTE_RE.sub(" ", text)
    if mentions_any(remote_clean, REMOTE_WORDS):
        score += 20
        reasons.append("remote job (+20)")
    elif mentions_any(remote_clean, HYBRID_WORDS):
        score += 10
        reasons.append("hybrid (+10)")

    unpaid_clean = _NEGATED_UNPAID_RE.sub(" ", text)
    paid_clean = _NON_COMP_PAID_RE.sub(" ", text)
    if mentions_any(unpaid_clean, UNPAID_WORDS):
        score -= 20
        reasons.append("unpaid (-20)")
    elif mentions_any(paid_clean, PAID_WORDS):
        score += 10
        reasons.append("paid (+10)")

    part_time_clean = _IGNORED_PART_TIME_RE.sub(" ", text)
    if mentions_any(part_time_clean, PART_TIME_WORDS):
        score -= 15
        reasons.append("part-time (-15)")

    if not job_skills:
        score -= 25
        reasons.append("no known skills listed (-25)")
    else:
        skill_points = round(
            SKILL_MAX_POINTS * len(matched) / (len(job_skills) + SKILL_SMOOTHING), 1
        )
        score += skill_points
        confidence_note = " [low confidence]" if len(job_skills) <= 2 else ""
        reasons.append(f"skills {len(matched)}/{len(job_skills)} (+{skill_points}){confidence_note}")

    return ScoredJob(
        job=job,
        score=score,
        matched_skills=sorted(matched),
        missing_skills=sorted(missing),
        reasons=reasons,
    )


def match_jobs(
    jobs: list[Job],
    user_skills: Iterable[str],
    known_skills: Iterable[str] | None = None,
    min_score: float = 0.0,
) -> list[ScoredJob]:
    user_canon = canonicalize_skills(user_skills)
    known_canon = canonicalize_skills(KNOWN_SKILLS if known_skills is None else known_skills)
    results: list[ScoredJob] = []
    for job in jobs:
        text = _combined_text(job)
        job_skills = extract_skills(text, known_canon)
        if disqualify_reason(job, job_skills, user_canon, text=text) is not None:
            continue
        scored = score_job(job, job_skills, user_canon, text=text)
        if scored.score < min_score:
            continue
        results.append(scored)
    results.sort(
        key=lambda r: (
            -r.score,
            -len(r.matched_skills),
            len(r.missing_skills),
            r.job.company.lower(),
            r.job.title.lower(),
        )
    )
    return results


def has_word(text: str, word: str) -> bool:
    return _compile_word_pattern(word).search(text) is not None


def mentions_any(text: str, words: Iterable[str]) -> bool:
    return any(has_word(text, w) for w in words)


def years_required(text: str) -> int:
    lowered = text.lower()
    found: list[int] = []
    for match in _YEARS_EXPERIENCE_RE.finditer(lowered):
        before = lowered[max(0, match.start() - 40):match.start()]
        after = lowered[match.end():match.end() + 30]
        if _NON_REQ_YEARS_BEFORE_RE.search(before):
            continue
        if _NON_REQ_YEARS_AFTER_RE.search(after):
            continue
        low, high = match.group(1), match.group(2)
        years = int(low) if low is not None else int(high)
        found.append(years)
    return max(found, default=0)