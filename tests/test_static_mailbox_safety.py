from pathlib import Path


def test_source_does_not_contain_imap_write_commands() -> None:
    forbidden = ["STORE", "EXPUNGE", "COPY", "MOVE", "APPEND"]
    source_files = sorted(Path("skip_workbench").glob("*.py"))
    hits: list[str] = []
    for path in source_files:
        text = path.read_text(encoding="utf-8")
        for command in forbidden:
            needle = f'"{command}"'
            if needle in text or f"'{command}'" in text:
                hits.append(f"{path}:{command}")
    assert hits == []
