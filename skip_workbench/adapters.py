from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json

from .config import ARCHIVE_JSONL_PATH, PST_IMPORT_STAGING_DIR
from .storage import append_jsonl, read_json, read_jsonl


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class ImportResult:
    source: str
    account: str | None
    imported_count: int
    staged_path: str | None = None
    note: str | None = None

    def as_dict(self) -> dict[str, Any]:
        result = {
            "source": self.source,
            "account": self.account,
            "imported_count": self.imported_count,
        }
        if self.staged_path:
            result["staged_path"] = self.staged_path
        if self.note:
            result["note"] = self.note
        return result


def stage_pst_path(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(str(path))
    PST_IMPORT_STAGING_DIR.mkdir(parents=True, exist_ok=True)
    staged = PST_IMPORT_STAGING_DIR / path.name
    if path.is_file():
        staged.write_bytes(path.read_bytes())
    return staged


def _load_external_records(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() in {".jsonl", ".ndjson"}:
        return read_jsonl(path)
    if path.suffix.lower() == ".json":
        data = read_json(path, [])
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict):
            items = data.get("items")
            if isinstance(items, list):
                return [item for item in items if isinstance(item, dict)]
    raise ValueError(f"Unsupported external import format: {path.suffix}")


def import_records_into_archive(
    path: Path,
    *,
    source: str,
    account: str,
    owner_person_id: str = "skip_owens",
) -> dict[str, Any]:
    external_records = _load_external_records(path)
    normalized = normalize_external_records(
        external_records,
        source=source,
        account=account,
        owner_person_id=owner_person_id,
    )
    archive_index = {record["stable_id"]: record for record in read_jsonl(ARCHIVE_JSONL_PATH)}
    new_records = []
    skipped = 0
    for record in normalized:
        stable_id = record.get("stable_id")
        if not stable_id:
            continue
        if stable_id in archive_index:
            skipped += 1
            continue
        archive_index[stable_id] = record
        new_records.append(record)
    if new_records:
        append_jsonl(ARCHIVE_JSONL_PATH, new_records)
    return {
        "source": source,
        "account": account,
        "input": str(path),
        "imported_count": len(new_records),
        "skipped_duplicates": skipped,
        "archive_path": str(ARCHIVE_JSONL_PATH),
    }


def import_pst_stub(path: Path, *, account: str, owner_person_id: str = "skip_owens") -> dict[str, Any]:
    """
    Current PST ingestion is a stub.

    We do not have a supported binary PST parser in the repo yet, so this command
    only stages the source path and returns a structured not-implemented result.
    """
    if path.suffix.lower() in {".jsonl", ".ndjson", ".json"} or path.is_dir():
        if path.is_dir():
            candidates = sorted(
                p for p in path.iterdir() if p.suffix.lower() in {".jsonl", ".ndjson", ".json"}
            )
            if not candidates:
                return ImportResult(
                    source="keyes_pst",
                    account=account,
                    imported_count=0,
                    note="No JSON/JSONL extract found in the directory. Binary PST parsing is not implemented yet.",
                ).as_dict()
            path = candidates[0]
        return import_records_into_archive(
            path,
            source="keyes_pst",
            account=account,
            owner_person_id=owner_person_id,
        )
    staged = stage_pst_path(path)
    return ImportResult(
        source="keyes_pst",
        account=account,
        imported_count=0,
        staged_path=str(staged),
        note="Binary PST parsing is not implemented yet. Use this command as the adapter stub.",
    ).as_dict()


def fetch_m365_stub(account: str) -> dict[str, Any]:
    return ImportResult(
        source="keyes_m365",
        account=account,
        imported_count=0,
        note="Microsoft Graph / OAuth ingestion is not implemented yet. Prefer Graph over IMAP for live Microsoft 365 sync.",
    ).as_dict()


def normalize_external_records(
    records: list[dict[str, Any]],
    *,
    source: str,
    account: str | None,
    owner_person_id: str | None = None,
    mailbox: str = "INBOX",
) -> list[dict[str, Any]]:
    normalized = []
    for record in records:
        body_raw = record.get("body_clean") or record.get("body_raw") or record.get("body_text") or record.get("body") or ""
        if isinstance(body_raw, bytes):
            body_raw = body_raw.decode("utf-8", errors="replace")
        synthetic = {
            "stable_id": record.get("stable_id") or record.get("message_id") or record.get("id") or "",
            "date": record.get("date"),
            "from": record.get("from") or [],
            "to": record.get("to") or [],
            "cc": record.get("cc") or [],
            "bcc": record.get("bcc") or [],
            "subject": record.get("subject") or "",
            "references": record.get("references"),
            "in_reply_to": record.get("in_reply_to"),
            "thread_refs": record.get("thread_refs") or [],
            "mailbox": record.get("mailbox") or mailbox,
            "source": source,
            "account": account,
            "owner_person_id": owner_person_id,
            "uid": record.get("uid"),
            "raw_path": record.get("raw_path"),
            "body_source": record.get("body_source") or "external",
            "body_text": record.get("body_text"),
            "body_html": record.get("body_html"),
            "body_raw": body_raw or None,
            "raw_size_bytes": record.get("raw_size_bytes"),
        }
        normalized.append(synthetic)
    return normalized
