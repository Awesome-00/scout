from .match import ScoredJob
import os
import smtplib
import ssl
from email.message import EmailMessage

SMTP_TIMEOUT = 20


def format_digest(results: list[ScoredJob], top: int = 15) -> str:
    if not results or top < 1:
        return ""
    lines: list[str] = []
    count = len(results)
    noun = "match" if count == 1 else "matches"
    if count > top:
        lines.append(
            f"Found {count} new {noun}. "
            f"Showing top {top} of {count} matches."
        )
    else:
        lines.append(f"Found {count} new {noun}.")

    lines.append("")
    for rank, sj in enumerate(results[:top], start=1):
        job = sj.job
        lines.append(f"#{rank}  {job.title}  (score {sj.score:.1f})")
        lines.append(f"    {job.company} | {job.location or 'location unknown'}")
        lines.append(f"    matched: {', '.join(sj.matched_skills) or 'none'}")
        lines.append(f"    missing: {', '.join(sj.missing_skills) or 'none'}")
        for reason in sj.reasons:
            lines.append(f"    - {reason}")
        lines.append(f"    {job.url}")
        lines.append("")
    return "\n".join(lines)


def send_email(subject: str, body: str) -> None:
    address = os.environ.get("SCOUT_EMAIL")
    password = os.environ.get("SCOUT_EMAIL_PASSWORD")
    if not address or not password:
        raise RuntimeError(
            "Missing SCOUT_EMAIL or SCOUT_EMAIL_PASSWORD environment variable."
        )

    host = os.environ.get("SCOUT_SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SCOUT_SMTP_PORT", "587"))

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = address
    msg["To"] = address
    msg.set_content(body)

    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=SMTP_TIMEOUT, context=context) as smtp:
            smtp.login(address, password)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=SMTP_TIMEOUT) as smtp:
            smtp.starttls(context=context)
            smtp.login(address, password)
            smtp.send_message(msg)