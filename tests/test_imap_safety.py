from skip_workbench import imap_client


class FakeImap:
    def __init__(self) -> None:
        self.selected: list[tuple[str, bool]] = []
        self.uid_calls: list[tuple[object, ...]] = []

    def login(self, email: str, password: str) -> tuple[str, list[bytes]]:
        return "OK", []

    def select(self, mailbox: str, readonly: bool = False) -> tuple[str, list[bytes]]:
        self.selected.append((mailbox, readonly))
        return "OK", []

    def uid(self, *args: object) -> tuple[str, list[object]]:
        self.uid_calls.append(args)
        if args[0] == "SEARCH":
            return "OK", [b"1"]
        if args[0] == "FETCH":
            return "OK", [(b"1", b"message bytes")]
        raise AssertionError(f"Unexpected uid call: {args!r}")

    def logout(self) -> tuple[str, list[bytes]]:
        return "OK", []


def test_search_selects_mailbox_readonly(monkeypatch) -> None:
    created: list[FakeImap] = []

    def fake_connect(host: str, port: int) -> FakeImap:
        imap = FakeImap()
        created.append(imap)
        return imap

    monkeypatch.setattr(imap_client.imaplib, "IMAP4_SSL", fake_connect)
    client = imap_client.YahooImapClient("imap.example.test", 993, "user@example.test", "secret")

    assert imap_client.search_recent_uids(client, mailbox="INBOX") == [1]
    assert created[0].selected == [("INBOX", True)]


def test_fetch_uses_body_peek(monkeypatch) -> None:
    created: list[FakeImap] = []

    def fake_connect(host: str, port: int) -> FakeImap:
        imap = FakeImap()
        created.append(imap)
        return imap

    monkeypatch.setattr(imap_client.imaplib, "IMAP4_SSL", fake_connect)
    client = imap_client.YahooImapClient("imap.example.test", 993, "user@example.test", "secret")

    assert imap_client.fetch_messages(client, mailbox="Sent") == [(1, b"message bytes")]
    assert all(selection == ("Sent", True) for imap in created for selection in imap.selected)
    fetch_calls = [call for imap in created for call in imap.uid_calls if call[0] == "FETCH"]
    assert fetch_calls == [("FETCH", "1", "(BODY.PEEK[])")]
