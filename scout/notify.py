from .match import ScoredJob
import os
import smtplib 
from email.message import EmailMessage

def format_digest(results: list[ScoredJob], top: int = 15) -> str:
    if not results:
        return ""
    lines: list[str] = []
    if len(results) > top:
        lines.append(
            f"Found {len(results)} new matches. "
            f"Showing top {top} of {len(results)} matches."
        )
    else:
        lines.append(f"Found {len(results)} new matches.")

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

    if port == 465:
        with smtplib.SMTP_SSL(host, port) as smtp:
            smtp.login(address, password)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port) as smtp:
            smtp.starttls()
            smtp.login(address, password)
            smtp.send_message(msg)