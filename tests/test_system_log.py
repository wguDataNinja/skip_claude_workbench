from pathlib import Path

from skip_workbench import system_log


def test_system_log_creates_header_and_redacts_credentials(tmp_path: Path) -> None:
    path = tmp_path / "SYSTEM_LOG.md"

    system_log.append_system_log(
        event="test event",
        command_summary="unit test",
        result="success",
        details={
            "output": "out/example",
            "secrets logged": "no",
            "password": "should-not-appear",
            "api_token": "also-should-not-appear",
        },
        path=path,
    )

    text = path.read_text(encoding="utf-8")
    assert text.startswith("# System Log")
    assert "test event" in text
    assert "out/example" in text
    assert "secrets logged: no" in text
    assert "should-not-appear" not in text
    assert "also-should-not-appear" not in text
    assert "<redacted>" in text


def test_log_system_event_does_not_raise_on_logging_failure(monkeypatch) -> None:
    def fail_append(**kwargs) -> None:
        raise OSError("blocked")

    monkeypatch.setattr(system_log, "append_system_log", fail_append)

    system_log.log_system_event(
        event="test failure",
        command_summary="unit test",
        result="failure",
        details={"token": "secret"},
    )
