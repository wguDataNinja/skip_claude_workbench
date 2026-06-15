from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import imaplib
from typing import Iterable


def imap_date(value: datetime) -> str:
    return value.strftime("%d-%b-%Y")


def normalize_since(value: str | None) -> str | None:
    if not value:
        return None
    try:
        dt = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return value
    return imap_date(dt)


@dataclass
class YahooImapClient:
    host: str
    port: int
    email: str
    password: str
    ssl: bool = True

    def connect(self) -> imaplib.IMAP4_SSL:
        if not self.ssl:
            raise ValueError("This workbench only supports IMAP over SSL.")
        return imaplib.IMAP4_SSL(self.host, self.port)


def search_recent_uids(
    client: YahooImapClient,
    *,
    since: str | None = None,
    limit: int | None = None,
    mailbox: str = "INBOX",
) -> list[int]:
    imap = client.connect()
    try:
        imap.login(client.email, client.password)
        imap.select(mailbox, readonly=True)
        criteria: list[str] = ["ALL"]
        if since:
            criteria = ["SINCE", normalize_since(since) or since]
        typ, data = imap.uid("SEARCH", None, *criteria)
        if typ != "OK":
            raise RuntimeError(f"IMAP search failed: {typ}")
        raw_uids = data[0].split() if data and data[0] else []
        uids = [int(uid) for uid in raw_uids]
        uids.sort()
        if limit is not None:
            uids = uids[-limit:]
        return uids
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def fetch_message_bytes(client: YahooImapClient, uid: int, mailbox: str = "INBOX") -> bytes:
    imap = client.connect()
    try:
        imap.login(client.email, client.password)
        imap.select(mailbox, readonly=True)
        typ, data = imap.uid("FETCH", str(uid), "(BODY.PEEK[])")
        if typ != "OK":
            raise RuntimeError(f"IMAP fetch failed for UID {uid}: {typ}")
        for item in data:
            if isinstance(item, tuple) and len(item) >= 2:
                return item[1]
        raise RuntimeError(f"IMAP fetch returned no message bytes for UID {uid}")
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def list_mailboxes(client: YahooImapClient) -> list[str]:
    imap = client.connect()
    try:
        imap.login(client.email, client.password)
        typ, data = imap.list()
        if typ != "OK":
            return []
        folders: list[str] = []
        for item in data:
            decoded = item.decode("utf-8", errors="replace") if isinstance(item, bytes) else str(item)
            parts = decoded.split(' "/" ')
            raw = (parts[-1] if len(parts) > 1 else decoded.strip().rsplit(" ", 1)[-1]).strip()
            raw = raw.strip('"')
            if raw:
                folders.append(raw)
        return sorted(set(folders))
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def mailbox_exists(client: YahooImapClient, mailbox: str) -> bool:
    imap = client.connect()
    try:
        imap.login(client.email, client.password)
        typ, _ = imap.select(mailbox, readonly=True)
        return typ == "OK"
    except Exception:
        return False
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def fetch_messages(client: YahooImapClient, *, since: str | None = None, limit: int | None = None, mailbox: str = "INBOX") -> list[tuple[int, bytes]]:
    uids = search_recent_uids(client, since=since, limit=limit, mailbox=mailbox)
    messages: list[tuple[int, bytes]] = []
    if not uids:
        return messages
    imap = client.connect()
    try:
        imap.login(client.email, client.password)
        imap.select(mailbox, readonly=True)
        for uid in uids:
            typ, data = imap.uid("FETCH", str(uid), "(BODY.PEEK[])")
            if typ != "OK":
                continue
            for item in data:
                if isinstance(item, tuple) and len(item) >= 2:
                    messages.append((uid, item[1]))
                    break
        return messages
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def fetch_messages_from_mailboxes(client: YahooImapClient, *, mailboxes: list[str], since: str | None = None, limit: int | None = None) -> dict[str, list[tuple[int, bytes]]]:
    result: dict[str, list[tuple[int, bytes]]] = {}
    for mailbox in mailboxes:
        if not mailbox_exists(client, mailbox):
            continue
        messages = fetch_messages(client, since=since, limit=limit, mailbox=mailbox)
        if messages:
            result[mailbox] = messages
    return result
