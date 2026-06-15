from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email import policy
from email.header import decode_header
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import getaddresses, parsedate_to_datetime
from hashlib import sha256
from html import unescape
from pathlib import Path
import email
import re
from typing import Any

try:
    from bs4 import BeautifulSoup
except Exception:  # pragma: no cover - optional dependency fallback
    BeautifulSoup = None


THREAD_MARKERS = [
    re.compile(r"^On .+ wrote:$", re.IGNORECASE),
    re.compile(r"^-----Original Message-----$", re.IGNORECASE),
    re.compile(r"^_{5,}$"),
]

FOOTER_MARKERS = [
    "unsubscribe",
    "manage preferences",
    "privacy policy",
    "view this email in browser",
    "view in browser",
    "sent from my iphone",
]


def decode_mime(value: str | None) -> str:
    if not value:
        return ""
    parts = []
    for chunk, encoding in decode_header(value):
        if isinstance(chunk, bytes):
            parts.append(chunk.decode(encoding or "utf-8", errors="replace"))
        else:
            parts.append(chunk)
    return "".join(parts).strip()


EMAIL_ADDR_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}")


def parse_addresses(raw_value: str | None) -> list[str]:
    if not raw_value:
        return []
    formatted: list[str] = []
    seen = set()
    for name, addr in getaddresses([raw_value]):
        name = decode_mime(name)
        addr = addr.strip()
        if addr:
            key = addr.lower()
            if key not in seen:
                seen.add(key)
                if name:
                    formatted.append(f"{name} <{addr}>")
                else:
                    formatted.append(addr)
        elif name:
            email_match = EMAIL_ADDR_RE.search(name)
            if email_match:
                extracted = email_match.group(0)
                key = extracted.lower()
                if key not in seen:
                    seen.add(key)
                    formatted.append(extracted)
            else:
                if name not in seen:
                    seen.add(name)
                    formatted.append(name)
    if not formatted:
        for match in EMAIL_ADDR_RE.finditer(raw_value):
            addr = match.group(0)
            key = addr.lower()
            if key not in seen:
                seen.add(key)
                formatted.append(addr)
    return formatted


def parse_date(raw_value: str | None) -> str | None:
    if not raw_value:
        return None
    try:
        dt = parsedate_to_datetime(raw_value)
    except Exception:
        return None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def message_id_from_headers(message: EmailMessage) -> str | None:
    value = decode_mime(message.get("Message-ID"))
    if not value:
        return None
    return value.strip().strip("<>")


def extract_body_parts(message: EmailMessage) -> tuple[str, str, str]:
    text_parts: list[str] = []
    html_parts: list[str] = []

    if message.is_multipart():
        for part in message.walk():
            content_type = part.get_content_type()
            disposition = (part.get_content_disposition() or "").lower()
            if disposition == "attachment":
                continue
            if content_type == "text/plain":
                payload = part.get_payload(decode=True)
                if payload is not None:
                    text_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
            elif content_type == "text/html":
                payload = part.get_payload(decode=True)
                if payload is not None:
                    html_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
    else:
        payload = message.get_payload(decode=True)
        content_type = message.get_content_type()
        if payload is not None:
            decoded = payload.decode(message.get_content_charset() or "utf-8", errors="replace")
            if content_type == "text/plain":
                text_parts.append(decoded)
            elif content_type == "text/html":
                html_parts.append(decoded)
            else:
                text_parts.append(decoded)

    text_body = "\n\n".join(part.strip("\r\n") for part in text_parts if part.strip())
    html_body = "\n\n".join(part.strip("\r\n") for part in html_parts if part.strip())
    preferred = text_body or html_to_text(html_body)
    return text_body, html_body, preferred


def html_to_text(html: str) -> str:
    if not html:
        return ""
    if BeautifulSoup is not None:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text("\n")
    else:  # pragma: no cover - fallback path
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.I | re.S)
        text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
        text = re.sub(r"</p\s*>", "\n\n", text, flags=re.I)
        text = re.sub(r"<[^>]+>", " ", text)
    text = unescape(text)
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_reply_chain(text: str) -> str:
    if not text:
        return ""
    lines = re.sub(r"\r\n?", "\n", text).split("\n")
    output: list[str] = []
    footer_run = 0
    for line in lines:
        stripped = line.strip()
        if any(marker.search(stripped) for marker in THREAD_MARKERS):
            break
        if stripped.startswith(">"):
            break
        lowered = stripped.lower()
        if any(marker in lowered for marker in FOOTER_MARKERS):
            footer_run += 1
            if footer_run >= 1:
                continue
        else:
            footer_run = 0
        output.append(line)
    cleaned = "\n".join(output)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def collapse_whitespace(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def stable_id_from_message(message_id: str | None, date_iso: str | None, sender: list[str], subject: str, body_source: str) -> str:
    if message_id:
        return f"msgid:{message_id}"
    payload = "\n".join([
        date_iso or "",
        "|".join(sender),
        subject or "",
        body_source or "",
    ])
    digest = sha256(payload.encode("utf-8", errors="replace")).hexdigest()
    return f"hash:{digest}"


def normalize_email_message(
    raw_bytes: bytes,
    *,
    mailbox: str,
    source: str,
    account: str | None = None,
    owner_person_id: str | None = None,
    uid: int | None = None,
    raw_path: str | None = None,
) -> dict[str, Any]:
    message = BytesParser(policy=policy.default).parsebytes(raw_bytes)
    body_text, body_html, preferred = extract_body_parts(message)
    date_iso = parse_date(decode_mime(message.get("Date")))
    sender = parse_addresses(decode_mime(message.get("From")))
    to = parse_addresses(decode_mime(message.get("To")))
    cc = parse_addresses(decode_mime(message.get("Cc")))
    bcc = parse_addresses(decode_mime(message.get("Bcc")))
    subject = decode_mime(message.get("Subject"))
    message_id = message_id_from_headers(message)
    references = decode_mime(message.get("References"))
    in_reply_to = decode_mime(message.get("In-Reply-To"))
    body_source = "text/plain" if body_text else ("text/html" if body_html else "unknown")
    stable_id = stable_id_from_message(message_id, date_iso, sender, subject, preferred or body_html or "")
    return {
        "stable_id": stable_id,
        "message_id": message_id,
        "date": date_iso,
        "from": sender,
        "to": to,
        "cc": cc,
        "bcc": bcc,
        "subject": subject,
        "references": references or None,
        "in_reply_to": in_reply_to or None,
        "thread_refs": [ref for ref in references.split() if ref] if references else [],
        "mailbox": mailbox,
        "source": source,
        "account": account,
        "owner_person_id": owner_person_id,
        "uid": uid,
        "raw_path": raw_path,
        "body_source": body_source,
        "body_text": body_text or None,
        "body_html": body_html or None,
        "body_raw": preferred or None,
        "raw_size_bytes": len(raw_bytes),
    }


def clean_message_body(record: dict[str, Any]) -> dict[str, Any]:
    body_raw = record.get("body_raw") or record.get("body_text") or ""
    body_html = record.get("body_html") or ""
    if body_html and not body_raw:
        body_raw = html_to_text(body_html)
    if not body_raw and body_html:
        body_raw = html_to_text(body_html)
    if not body_raw:
        body_raw = ""
    cleaned = strip_reply_chain(body_raw)
    cleaned = collapse_whitespace(cleaned)
    if not cleaned and body_html:
        cleaned = collapse_whitespace(strip_reply_chain(html_to_text(body_html)))
    return {
        **record,
        "body_raw_preserved": record.get("body_raw") or record.get("body_text") or record.get("body_html") or None,
        "body_clean": cleaned or None,
    }


def truncate_text(text: str | None, max_chars: int) -> str:
    if not text:
        return ""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "…"
