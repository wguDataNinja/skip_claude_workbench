from pathlib import Path

from skip_workbench import cli


def test_generated_context_draft_does_not_include_body_fields(monkeypatch, tmp_path: Path) -> None:
    output = tmp_path / "Skip-Claude-Context-Draft.md"
    monkeypatch.setattr(cli, "CLAUDE_WORKSPACE_OUT", tmp_path)
    monkeypatch.setattr(cli, "CONTEXT_DRAFT_PATH", output)
    monkeypatch.setattr(cli, "ensure_directories", lambda: None)
    monkeypatch.setattr(cli, "ensure_knowledge_skeleton", lambda: None)

    def fake_read_jsonl(path: Path) -> list[dict[str, object]]:
        if path == cli.CONTACTS_PATH:
            return [
                {
                    "email_address": "sender@example.test",
                    "display_names": ["Sender Example"],
                    "domains": ["example.test"],
                    "message_count": 3,
                }
            ]
        if path == cli.BUSINESSES_PATH:
            return [
                {
                    "name": "example.test",
                    "domains": ["example.test"],
                    "email_identities": ["*@example.test"],
                }
            ]
        if path == cli.EMAIL_CLASSIFICATIONS_PATH:
            return [
                {
                    "importance": "low",
                    "topic_ids": ["operations"],
                    "source": "generic-imap",
                    "sender": ["Sender Example <sender@example.test>"],
                    "body_clean": "do not include this body field",
                    "body_raw": "do not include this raw body",
                    "body_text": "do not include this text body",
                    "body_html": "<p>do not include this html body</p>",
                    "reason": "Deterministic heuristic pass; no unresolved mapping flags",
                }
            ]
        if path == cli.REVIEW_QUEUE_PATH:
            return []
        return []

    monkeypatch.setattr(cli, "read_jsonl", fake_read_jsonl)

    cli.generate_context_draft_impl()
    text = output.read_text(encoding="utf-8")

    assert "## Proposed Contacts by Volume" in text
    assert "Proposed Important People" not in text
    for field in ["body_clean", "body_raw", "body_text", "body_html"]:
        assert field not in text
    assert "do not include this" not in text
