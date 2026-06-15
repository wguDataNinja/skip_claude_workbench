from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any
import sys


SYSTEM_LOG_PATH = Path(__file__).resolve().parent.parent / "SYSTEM_LOG.md"

SYSTEM_LOG_HEADER = """# System Log
Mandatory operational log for Skip Workbench.
This log records:
- automatic CLI/script operations that touch local email-derived data or generated context
- manual actions involving Skip's real accounts, devices, email data, backups, remote support, or account connections
Do not paste passwords, recovery codes, app passwords, raw email bodies, full private headers, private client data, or sensitive financial/legal/medical content into this log.
This log is metadata-only.
"""

REDACT_KEYWORDS = (
    "password",
    "app_password",
    "token",
    "secret",
    "credential",
    "authorization",
    "cookie",
    "recovery",
)


def local_timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _is_credential_key(key: str) -> bool:
    lowered = key.lower()
    if lowered in {"secrets logged", "secret logged"}:
        return False
    return any(keyword in lowered for keyword in REDACT_KEYWORDS)


def _sanitize_value(key: str, value: Any) -> str:
    if _is_credential_key(key):
        return "<redacted>"
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (list, tuple, set)):
        return ", ".join(_sanitize_value(key, item) for item in value) if value else "none"
    if isinstance(value, dict):
        parts = []
        for subkey, subvalue in sorted(value.items(), key=lambda item: str(item[0])):
            parts.append(f"{subkey}={_sanitize_value(str(subkey), subvalue)}")
        return "; ".join(parts) if parts else "none"
    text = str(value).replace("\r", " ").replace("\n", " ").strip()
    return text if text else "none"


def format_system_log_entry(
    *,
    event: str,
    command_summary: str,
    result: str,
    details: dict[str, Any] | None = None,
) -> str:
    lines = [
        "",
        f"## {local_timestamp()} - {event}",
        f"- Command summary: {_sanitize_value('command_summary', command_summary)}",
        f"- Result: {_sanitize_value('result', result)}",
    ]
    for key, value in (details or {}).items():
        lines.append(f"- {key}: {_sanitize_value(str(key), value)}")
    return "\n".join(lines).rstrip() + "\n"


def ensure_system_log_header(path: Path = SYSTEM_LOG_PATH) -> None:
    if not path.exists():
        path.write_text(SYSTEM_LOG_HEADER.rstrip() + "\n", encoding="utf-8")
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("# System Log"):
        path.write_text(SYSTEM_LOG_HEADER.rstrip() + "\n\n" + text, encoding="utf-8")


def append_system_log(
    *,
    event: str,
    command_summary: str,
    result: str,
    details: dict[str, Any] | None = None,
    path: Path = SYSTEM_LOG_PATH,
) -> None:
    ensure_system_log_header(path)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(format_system_log_entry(
            event=event,
            command_summary=command_summary,
            result=result,
            details=details,
        ))


def log_system_event(
    *,
    event: str,
    command_summary: str,
    result: str,
    details: dict[str, Any] | None = None,
) -> None:
    try:
        append_system_log(
            event=event,
            command_summary=command_summary,
            result=result,
            details=details,
        )
    except Exception as exc:  # pragma: no cover - defensive trust logging path
        print(f"Warning: failed to append SYSTEM_LOG.md: {exc}", file=sys.stderr)
