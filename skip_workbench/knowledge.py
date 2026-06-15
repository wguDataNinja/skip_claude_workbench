from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
import re
from pathlib import Path
from typing import Any, Iterable

from .config import (
    BUSINESSES_PATH,
    CLASSIFICATION_RULES_PATH,
    CONTACTS_PATH,
    EMAIL_CLASSIFICATIONS_PATH,
    ENTITIES_PATH,
    EVENTS_PATH,
    ISSUES_PATH,
    KNOWLEDGE_DIR,
    PEOPLE_PATH,
    REVIEW_QUEUE_PATH,
)
from .normalize import decode_mime, parse_addresses, strip_reply_chain, truncate_text
from .storage import read_json, read_jsonl, write_json, write_jsonl


EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?:(?:\+?1[\s.-]*)?(?:\(?\d{3}\)?[\s.-]*)\d{3}[\s.-]*\d{4})"
)
MONEY_RE = re.compile(r"(?<!\w)(?:[$€£]\s?\d[\d,]*(?:\.\d{2})?|\d[\d,]*(?:\.\d{2})?\s?(?:usd|dollars?))", re.I)
DATE_RE = re.compile(
    r"\b(?:"
    r"\d{4}-\d{2}-\d{2}"
    r"|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{1,2}(?:,\s+\d{4})?"
    r"|(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    r")\b",
    re.I,
)
DEADLINE_RE = re.compile(r"\b(?:due|deadline|by\s+\w+|urgent|asap|today|tomorrow|eod|end of day)\b", re.I)
LEGAL_RE = re.compile(r"\b(?:legal|lawsuit|contract|agreement|counsel|attorney|court|compliance|liability)\b", re.I)
FINANCIAL_RE = re.compile(r"\b(?:invoice|payment|payable|receivable|billing|refund|bank|wire|check|transaction|money)\b", re.I)
ACTION_RE = re.compile(r"\b(?:please|need to|action required|follow up|reply|respond|confirm|review|send)\b", re.I)
BUSINESS_HINT_RE = re.compile(r"\b(?:llc|inc|corp|corporation|group|company|co\.|studio|partners|ventures|realty|properties|consulting)\b", re.I)
PERSON_HINT_RE = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\b")
ATTACHMENT_HINT_RE = re.compile(r"\b(?:attach|attachment|attached|invoice|receipt|statement|pdf|docx?|xlsx?)\b", re.I)

ENTITY_NOISE_WORDS = {
    "email", "template", "view", "reply", "click", "manage", "unsubscribe",
    "privacy", "policy", "notification", "read more", "help center",
    "preferences", "terms", "service", "rights reserved", "footer",
    "forward", "delete", "archive", "spam", "report", "this message",
    "sent from", "browser", "newsletter", "digest", "daily", "weekly",
    "yahoo", "reddit", "amazon", "hubspot", "papermod", "hugo",
}
ENTITY_NOISE_PATTERNS: list[re.Pattern] = [
    re.compile(r"\b(email\s*template|template\s*email)\b", re.I),
    re.compile(r"\b(view\s*(reply|this|in|online))\b", re.I),
    re.compile(r"\b(read\s*more)\b", re.I),
    re.compile(r"\b(help\s*center)\b", re.I),
    re.compile(r"\b(all\s*rights\s*reserved)\b", re.I),
    re.compile(r"\b(manage\s*preferences)\b", re.I),
    re.compile(r"\b(privacy\s*policy)\b", re.I),
    re.compile(r"\b(terms\s*of\s*service)\b", re.I),
    re.compile(r"\b(sent\s*from\s*(my|mail))\b", re.I),
]

COMMON_FALSE_PEOPLE = {
    "san francisco", "new york", "united states", "los angeles",
    "email template", "view reply", "read more", "help center",
    "privacy policy", "terms of service", "all rights reserved",
    "manage preferences", "zoom recording", "open letter",
    "yahoo", "reddit", "team yahoo",
}

COMMON_FALSE_BUSINESSES = {
    "email template", "view reply", "read more", "help center",
    "privacy policy", "terms of service",
}


def _is_noisy_entity(label: str) -> bool:
    lowered = label.lower().strip()
    if lowered in COMMON_FALSE_PEOPLE:
        return True
    if any(noise in lowered for noise in ENTITY_NOISE_WORDS):
        return True
    for pat in ENTITY_NOISE_PATTERNS:
        if pat.search(label):
            return True
    return False
GENERIC_MAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "mail.yahoo.com",
    "cc.yahoo.com",
    "login.yahoo.com",
    "member.bf1.yahoo.com",
    "outlook.com",
    "hotmail.com",
    "live.com",
    "msn.com",
    "icloud.com",
    "me.com",
    "aol.com",
    "proton.me",
    "protonmail.com",
    "fastmail.com",
    "redditmail.com",
    "amazonses.com",
}


DEFAULT_RULES = {
    "version": 1,
    "topic_keywords": {
        "security": ["password", "login", "sign in", "security", "verification", "two-step"],
        "billing": ["invoice", "billing", "payment", "refund", "payable", "receivable"],
        "legal": ["legal", "attorney", "contract", "agreement", "court", "compliance"],
        "operations": ["schedule", "meeting", "appointment", "call", "follow up"],
        "vendor": ["vendor", "supplier", "contractor", "proposal", "quote", "estimate"],
    },
}


def ensure_knowledge_skeleton() -> None:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    if not CLASSIFICATION_RULES_PATH.exists():
        write_json(CLASSIFICATION_RULES_PATH, DEFAULT_RULES)
    for path in [
        CONTACTS_PATH,
        BUSINESSES_PATH,
        PEOPLE_PATH,
        ENTITIES_PATH,
        ISSUES_PATH,
        EVENTS_PATH,
        REVIEW_QUEUE_PATH,
        EMAIL_CLASSIFICATIONS_PATH,
    ]:
        if not path.exists():
            write_jsonl(path, [])


def _stable_id(prefix: str, value: str) -> str:
    digest = sha256(value.encode("utf-8", errors="replace")).hexdigest()
    return f"{prefix}:{digest[:24]}"


def _norm_email(value: str) -> str:
    return value.strip().lower()


def _primary_email_address(values: Iterable[str]) -> str | None:
    for value in values:
        match = EMAIL_RE.search(value or "")
        if match:
            return _norm_email(match.group(0))
    return None


def normalize_source_label(source: Any) -> str:
    lowered = str(source or "").lower()
    if lowered in {"generic-imap", "generic_imap"}:
        return "generic-imap"
    if lowered in {"yahoo-imap", "yahoo_imap", "yahoo"} or "yahoo" in lowered:
        return "yahoo"
    if lowered == "keyes_m365" or any(token in lowered for token in {"microsoft365", "office365", "exchange", "godaddy"}):
        return "keyes_m365"
    if "keyes_pst" in lowered or "pst" in lowered:
        return "keyes_pst"
    if lowered == "outlook_export" or "export" in lowered:
        return "outlook_export"
    return "unknown"


def extract_mentioned_emails(text: str) -> list[str]:
    return sorted({_norm_email(match.group(0)) for match in EMAIL_RE.finditer(text or "")})


def extract_phone_numbers(text: str) -> list[str]:
    values = []
    for match in PHONE_RE.finditer(text or ""):
        raw = re.sub(r"\s+", " ", match.group(0)).strip()
        values.append(raw)
    return sorted(set(values))


def extract_money(text: str) -> list[str]:
    return sorted({match.group(0).strip() for match in MONEY_RE.finditer(text or "")})


def extract_dates(text: str) -> list[str]:
    return sorted({match.group(0).strip() for match in DATE_RE.finditer(text or "")})


def extract_person_names(text: str) -> list[str]:
    candidates = []
    for match in PERSON_HINT_RE.finditer(text or ""):
        value = match.group(1).strip()
        if len(value.split()) > 3:
            continue
        if _is_noisy_entity(value):
            continue
        candidates.append(value)
    return sorted(set(candidates))


def extract_business_names(text: str) -> list[str]:
    candidates = set()
    for line in re.split(r"[\n\r]+", text or ""):
        if BUSINESS_HINT_RE.search(line):
            cleaned = re.sub(r"\s+", " ", line).strip(" -•\t")
            if 2 <= len(cleaned.split()) <= 8:
                if not _is_noisy_entity(cleaned) and cleaned.lower() not in COMMON_FALSE_BUSINESSES:
                    candidates.add(cleaned)
    return sorted(candidates)


def classify_importance(text: str) -> str:
    lowered = (text or "").lower()
    if LEGAL_RE.search(lowered) or FINANCIAL_RE.search(lowered):
        return "high"
    if DEADLINE_RE.search(lowered) or ACTION_RE.search(lowered):
        return "medium"
    return "low"


def classify_time_sensitivity(text: str) -> str:
    lowered = (text or "").lower()
    if re.search(r"\b(overdue|urgent|asap|immediately|today|tomorrow|eod)\b", lowered):
        return "soon"
    if re.search(r"\b(deadline|due|this week|next week)\b", lowered):
        return "soon"
    if re.search(r"\b(later|sometime|eventually)\b", lowered):
        return "none"
    return "unknown"


def classify_historical_value(text: str, messages_with_same_sender: int, has_identity_gap: bool) -> str:
    lowered = (text or "").lower()
    if has_identity_gap:
        return "high"
    if LEGAL_RE.search(lowered) or FINANCIAL_RE.search(lowered):
        return "high"
    if messages_with_same_sender >= 3:
        return "medium"
    if extract_person_names(text) or extract_business_names(text):
        return "medium"
    return "low"


def _contact_id_for_email(email_address: str) -> str:
    return _stable_id("contact", _norm_email(email_address))


def _business_id_for_domain(domain: str) -> str:
    return _stable_id("business", domain.lower())


def load_classification_rules() -> dict[str, Any]:
    ensure_knowledge_skeleton()
    return read_json(CLASSIFICATION_RULES_PATH, DEFAULT_RULES)


def build_contact_index(archive_records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    ensure_knowledge_skeleton()
    contacts: dict[str, dict[str, Any]] = {}
    people: dict[str, dict[str, Any]] = {}
    businesses: dict[str, dict[str, Any]] = {}
    entities: dict[str, dict[str, Any]] = {}
    email_counts_by_sender = Counter()

    for record in archive_records:
        raw_from = record.get("from") or []
        raw_to = record.get("to") or []
        raw_cc = record.get("cc") or []
        raw_bcc = record.get("bcc") or []
        all_addresses = []
        for value in [*raw_from, *raw_to, *raw_cc, *raw_bcc]:
            if value:
                all_addresses.extend(parse_addresses(value))
        for addr in all_addresses:
            email_match = EMAIL_RE.search(addr)
            if not email_match:
                continue
            email_address = _norm_email(email_match.group(0))
            contact = contacts.setdefault(
                email_address,
                {
                    "contact_id": _contact_id_for_email(email_address),
                    "email_address": email_address,
                    "display_names": [],
                    "domains": [],
                    "message_count": 0,
                    "first_seen": record.get("date"),
                    "last_seen": record.get("date"),
                    "person_id": None,
                    "business_ids": [],
                    "notes": "",
                },
            )
            contact["message_count"] += 1
            contact["last_seen"] = record.get("date") or contact["last_seen"]
            contact["display_names"].extend([part for part in re.split(r"<|>", addr) if part and "@" not in part])
            domain = email_address.split("@")[-1]
            contact["domains"] = sorted(set(contact["domains"] + [domain]))
            if domain:
                business_id = _business_id_for_domain(domain)
                businesses.setdefault(
                    business_id,
                    {
                        "business_id": business_id,
                        "name": domain,
                        "domains": [domain],
                        "email_identities": [f"*@{domain}"],
                        "notes": "",
                    },
                )
                if business_id not in contact["business_ids"]:
                    contact["business_ids"].append(business_id)
        sender_text = " ".join(raw_from) if isinstance(raw_from, list) else str(raw_from)
        if sender_text:
            email_counts_by_sender[sender_text] += 1
        subject = record.get("subject") or ""
        body = record.get("body_clean") or record.get("body_raw") or record.get("body_text") or ""
        combined = f"{subject}\n{body}"
        for name in extract_person_names(combined):
            entity_id = _stable_id("entity", f"person:{name.lower()}")
            entities.setdefault(
                entity_id,
                {
                    "entity_id": entity_id,
                    "label": name,
                    "entity_type": "person_candidate",
                    "mentions": 0,
                    "notes": "",
                },
            )
            entities[entity_id]["mentions"] += 1
        for name in extract_business_names(combined):
            entity_id = _stable_id("entity", f"business:{name.lower()}")
            entities.setdefault(
                entity_id,
                {
                    "entity_id": entity_id,
                    "label": name,
                    "entity_type": "business_candidate",
                    "mentions": 0,
                    "notes": "",
                },
            )
            entities[entity_id]["mentions"] += 1

    write_jsonl(CONTACTS_PATH, sorted(contacts.values(), key=lambda r: r["email_address"]))
    write_jsonl(BUSINESSES_PATH, sorted(businesses.values(), key=lambda r: r["business_id"]))
    write_jsonl(PEOPLE_PATH, sorted(people.values(), key=lambda r: r.get("person_id", "")))
    write_jsonl(ENTITIES_PATH, sorted(entities.values(), key=lambda r: r["entity_id"]))
    if not ISSUES_PATH.exists():
        write_jsonl(ISSUES_PATH, [])
    if not EVENTS_PATH.exists():
        write_jsonl(EVENTS_PATH, [])
    return {
        "contacts_count": len(contacts),
        "people_count": len(people),
        "businesses_count": len(businesses),
        "entities_count": len(entities),
    }


def _look_up_known_businesses(text: str, businesses: Iterable[dict[str, Any]]) -> list[str]:
    lowered = (text or "").lower()
    matches = []
    for record in businesses:
        business_id = record.get("business_id")
        if not business_id:
            continue
        haystacks = [
            str(record.get("name", "")).lower(),
            " ".join(record.get("domains", [])).lower(),
            " ".join(record.get("email_identities", [])).lower(),
        ]
        if any(value and value in lowered for value in haystacks):
            matches.append(business_id)
    return sorted(set(matches))


def _look_up_known_people(text: str, people: Iterable[dict[str, Any]]) -> list[str]:
    lowered = (text or "").lower()
    matches = []
    for record in people:
        person_id = record.get("person_id")
        if not person_id:
            continue
        haystacks = [
            str(record.get("name", "")).lower(),
            " ".join(record.get("email_identities", [])).lower(),
        ]
        if any(value and value in lowered for value in haystacks):
            matches.append(person_id)
    return sorted(set(matches))


def _derive_topics(text: str, rules: dict[str, Any]) -> list[str]:
    lowered = (text or "").lower()
    topic_keywords = rules.get("topic_keywords", {})
    topics = []
    for topic_id, keywords in topic_keywords.items():
        if any(keyword in lowered for keyword in keywords):
            topics.append(topic_id)
    return sorted(set(topics))


def classify_email_record(
    record: dict[str, Any],
    *,
    contacts: Iterable[dict[str, Any]] | None = None,
    businesses: Iterable[dict[str, Any]] | None = None,
    people: Iterable[dict[str, Any]] | None = None,
    rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ensure_knowledge_skeleton()
    rules = rules or load_classification_rules()
    contacts = list(contacts or read_jsonl(CONTACTS_PATH))
    businesses = list(businesses or read_jsonl(BUSINESSES_PATH))
    people = list(people or read_jsonl(PEOPLE_PATH))

    text = "\n".join(
        part
        for part in [
            record.get("subject") or "",
            record.get("body_clean") or "",
            record.get("body_raw") or "",
        ]
        if part
    )
    sender = record.get("from") or []
    to = record.get("to") or []
    cc = record.get("cc") or []
    bcc = record.get("bcc") or []
    all_addresses = []
    for value in [*sender, *to, *cc, *bcc]:
        if value:
            all_addresses.extend(parse_addresses(value))
    mentioned_emails = sorted(set(extract_mentioned_emails(text) + [m.group(0).lower() for m in EMAIL_RE.finditer(" ".join(all_addresses))]))
    addresses = sorted(set(all_addresses + mentioned_emails))
    business_ids = _look_up_known_businesses(text, businesses)
    person_ids = _look_up_known_people(text, people)
    if not person_ids:
        person_ids = []
    topic_ids = _derive_topics(text, rules)
    detected_people = extract_person_names(text)
    detected_businesses = extract_business_names(text)
    entity_ids = []
    for name in detected_people:
        entity_ids.append(_stable_id("entity", f"person:{name.lower()}"))
    for name in detected_businesses:
        entity_ids.append(_stable_id("entity", f"business:{name.lower()}"))
    for address in addresses:
        if "@" in address:
            entity_ids.append(_contact_id_for_email(address.split("<")[-1].rstrip(">")))
    entity_ids = sorted(set(entity_ids))

    body_text = record.get("body_clean") or record.get("body_raw") or ""
    sender_domain = ""
    primary_sender = _primary_email_address(sender)
    if primary_sender:
        sender_domain = primary_sender.split("@")[-1]
    business_lookup_gap = not business_ids and bool(detected_businesses or (sender_domain and sender_domain not in GENERIC_MAIL_DOMAINS))
    identity_gap = any(
        addr.lower() in {"skipowens@yahoo.com", "sowens@thekeyesgroup.net"}
        or "thekeyesgroup.net" in addr.lower()
        for addr in all_addresses
    ) and not person_ids

    needs_skip_review = bool(
        identity_gap
        or LEGAL_RE.search(text)
        or FINANCIAL_RE.search(text)
        or (business_lookup_gap and sender_domain not in GENERIC_MAIL_DOMAINS)
    )

    importance = classify_importance(text)
    time_sensitivity = classify_time_sensitivity(text)
    historical_value = classify_historical_value(text, messages_with_same_sender=len(all_addresses), has_identity_gap=identity_gap)
    if identity_gap and importance == "low":
        importance = "medium"
    action_required = bool(ACTION_RE.search(text) or DEADLINE_RE.search(text) or FINANCIAL_RE.search(text) or LEGAL_RE.search(text))
    reason_parts = []
    if identity_gap:
        reason_parts.append("Possible Keyes Group business context")
    if business_lookup_gap:
        reason_parts.append("Unknown or unmapped business context")
    if LEGAL_RE.search(text):
        reason_parts.append("Contains legal cue")
    if FINANCIAL_RE.search(text):
        reason_parts.append("Contains financial cue")
    if DEADLINE_RE.search(text):
        reason_parts.append("Contains deadline cue")
    if ACTION_RE.search(text):
        reason_parts.append("Contains action cue")
    if not reason_parts:
        reason_parts.append("Deterministic heuristic pass; no unresolved mapping flags")

    return {
        "email_id": record.get("stable_id"),
        "stable_id": record.get("stable_id"),
        "date": record.get("date"),
        "sender": sender,
        "recipients": to,
        "cc": cc,
        "bcc": bcc,
        "subject": record.get("subject"),
        "people_ids": person_ids,
        "business_ids": business_ids,
        "entity_ids": entity_ids,
        "topic_ids": topic_ids,
        "issue_ids": [],
        "importance": importance,
        "time_sensitivity": time_sensitivity,
        "action_required": action_required,
        "historical_value": historical_value,
        "reason": "; ".join(reason_parts),
        "needs_skip_review": needs_skip_review,
        "extracted": {
            "people": detected_people,
            "businesses": detected_businesses,
            "emails": extract_mentioned_emails(text),
            "addresses": addresses,
            "phone_numbers": extract_phone_numbers(text),
            "money": extract_money(text),
            "dates": extract_dates(text),
            "attachments": bool(ATTACHMENT_HINT_RE.search(text)),
            "thread_refs": record.get("references") or record.get("in_reply_to") or [],
        },
        "source": normalize_source_label(record.get("source")),
        "account": primary_sender or record.get("account") or _primary_email_address(to) or "",
        "owner_person_id": "skip_owens"
        if any(
            addr.lower() in {"skipowens@yahoo.com", "sowens@thekeyesgroup.net"}
            or "thekeyesgroup.net" in addr.lower()
            for addr in all_addresses
        )
        else record.get("owner_person_id") or None,
        "mailbox": record.get("mailbox"),
    }


def classify_export_records(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    ensure_knowledge_skeleton()
    contacts = read_jsonl(CONTACTS_PATH)
    businesses = read_jsonl(BUSINESSES_PATH)
    people = read_jsonl(PEOPLE_PATH)
    rules = load_classification_rules()
    return [classify_email_record(record, contacts=contacts, businesses=businesses, people=people, rules=rules) for record in records]


def propose_review_items(classifications: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    items = []
    for record in classifications:
        if not record.get("needs_skip_review"):
            continue
        items.append(
            {
                "review_id": _stable_id("review", str(record.get("email_id"))),
                "email_id": record.get("email_id"),
                "date": record.get("date"),
                "subject": record.get("subject"),
                "reason": record.get("reason"),
                "business_ids": record.get("business_ids", []),
                "people_ids": record.get("people_ids", []),
                "importance": record.get("importance"),
                "time_sensitivity": record.get("time_sensitivity"),
                "historical_value": record.get("historical_value"),
                "state": "open",
            }
        )
    return items


def knowledge_status() -> dict[str, Any]:
    ensure_knowledge_skeleton()
    return {
        "knowledge_dir": str(KNOWLEDGE_DIR),
        "contacts_count": len(read_jsonl(CONTACTS_PATH)),
        "businesses_count": len(read_jsonl(BUSINESSES_PATH)),
        "people_count": len(read_jsonl(PEOPLE_PATH)),
        "entities_count": len(read_jsonl(ENTITIES_PATH)),
        "issues_count": len(read_jsonl(ISSUES_PATH)),
        "events_count": len(read_jsonl(EVENTS_PATH)),
        "classifications_count": len(read_jsonl(EMAIL_CLASSIFICATIONS_PATH)),
        "review_queue_count": len(read_jsonl(REVIEW_QUEUE_PATH)),
        "rules_path": str(CLASSIFICATION_RULES_PATH),
    }
