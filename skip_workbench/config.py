from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - optional dependency fallback
    load_dotenv = None


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
ARCHIVE_DIR = DATA_DIR / "archive"
NORMALIZED_DIR = DATA_DIR / "normalized"
EXPORTS_DIR = DATA_DIR / "exports"
STATE_DIR = DATA_DIR / "state"
ANALYSIS_DIR = DATA_DIR / "analysis"
KNOWLEDGE_DIR = DATA_DIR / "knowledge"
NOTES_DIR = BASE_DIR / "notes"

FETCH_STATE_PATH = STATE_DIR / "fetch_state.json"
PROCESSED_IDS_PATH = STATE_DIR / "processed_ids.json"
ARCHIVE_JSONL_PATH = ARCHIVE_DIR / "emails.jsonl"
PROCESSED_JSONL_PATH = NORMALIZED_DIR / "emails_normalized.jsonl"
EXPORT_JSONL_PATH = EXPORTS_DIR / "new_for_agent.jsonl"
EXPORT_MD_PATH = EXPORTS_DIR / "new_for_agent.md"
EXPORT_INDEX_PATH = EXPORTS_DIR / "email_index.json"
EMAIL_CLASSIFICATIONS_PATH = ANALYSIS_DIR / "email_classifications.jsonl"
REVIEW_QUEUE_PATH = KNOWLEDGE_DIR / "unresolved_review_queue.jsonl"
CONTACTS_PATH = KNOWLEDGE_DIR / "contacts.jsonl"
BUSINESSES_PATH = KNOWLEDGE_DIR / "businesses.jsonl"
PEOPLE_PATH = KNOWLEDGE_DIR / "people.jsonl"
ENTITIES_PATH = KNOWLEDGE_DIR / "entities.jsonl"
ISSUES_PATH = KNOWLEDGE_DIR / "issues.jsonl"
EVENTS_PATH = KNOWLEDGE_DIR / "events.jsonl"
CLASSIFICATION_RULES_PATH = KNOWLEDGE_DIR / "classification_rules.json"
PST_IMPORT_STAGING_DIR = DATA_DIR / "pst_imports"


def ensure_directories() -> None:
    for path in [
        DATA_DIR,
        RAW_DIR,
        ARCHIVE_DIR,
        NORMALIZED_DIR,
        EXPORTS_DIR,
        STATE_DIR,
        ANALYSIS_DIR,
        KNOWLEDGE_DIR,
        PST_IMPORT_STAGING_DIR,
        NOTES_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def _load_env_file() -> None:
    if load_dotenv is not None:
        load_dotenv(BASE_DIR / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    yahoo_email: str | None
    yahoo_app_password: str | None
    yahoo_imap_host: str
    imap_email: str | None
    imap_password: str | None
    imap_host: str
    imap_port: int
    imap_ssl: bool
    max_body_chars: int
    fetch_mailboxes: list[str]


DEFAULT_FETCH_MAILBOXES = ["INBOX", "Sent"]


def load_settings() -> Settings:
    _load_env_file()
    raw = os.getenv("FETCH_MAILBOXES", ",".join(DEFAULT_FETCH_MAILBOXES))
    mailboxes = [m.strip() for m in raw.split(",") if m.strip()]
    return Settings(
        yahoo_email=os.getenv("YAHOO_EMAIL") or None,
        yahoo_app_password=os.getenv("YAHOO_APP_PASSWORD") or None,
        yahoo_imap_host=os.getenv("YAHOO_IMAP_HOST", "imap.mail.yahoo.com"),
        imap_email=os.getenv("IMAP_EMAIL") or None,
        imap_password=os.getenv("IMAP_PASSWORD") or None,
        imap_host=os.getenv("IMAP_HOST", "imap.mail.yahoo.com"),
        imap_port=int(os.getenv("IMAP_PORT", "993")),
        imap_ssl=os.getenv("IMAP_SSL", "true").strip().lower() in {"1", "true", "yes", "on"},
        max_body_chars=int(os.getenv("MAX_BODY_CHARS", "4000")),
        fetch_mailboxes=mailboxes,
    )


def require_credentials(settings: Settings) -> None:
    missing = []
    if not settings.yahoo_email:
        missing.append("YAHOO_EMAIL")
    if not settings.yahoo_app_password:
        missing.append("YAHOO_APP_PASSWORD")
    if missing:
        raise SystemExit(
            "Missing required environment variables: " + ", ".join(missing) + ". "
            "Set them in .env before fetching email."
        )


def require_imap_credentials(settings: Settings) -> None:
    missing = []
    if not settings.imap_email:
        missing.append("IMAP_EMAIL")
    if not settings.imap_password:
        missing.append("IMAP_PASSWORD")
    if not settings.imap_host:
        missing.append("IMAP_HOST")
    if missing:
        raise SystemExit(
            "Missing required environment variables: " + ", ".join(missing) + ". "
            "Set them in .env before fetching from a generic IMAP source."
        )
