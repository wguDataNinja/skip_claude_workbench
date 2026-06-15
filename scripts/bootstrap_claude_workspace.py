#!/usr/bin/env python3
from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import shutil
import sys


TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates" / "claude_workspace"
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from skip_workbench.system_log import log_system_event


def main() -> int:
    parser = ArgumentParser(description="Bootstrap a Claude workspace from templates")
    parser.add_argument("--out", required=True, type=Path, help="Target directory")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    args = parser.parse_args()

    if not TEMPLATE_DIR.is_dir():
        print(f"Template directory not found: {TEMPLATE_DIR}")
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    copied = 0
    skipped = 0

    for item in TEMPLATE_DIR.iterdir():
        dest = args.out / item.name
        if dest.exists() and not args.force:
            print(f"Skip existing: {dest}")
            skipped += 1
            continue
        if item.is_file():
            shutil.copy2(item, dest)
            copied += 1
            print(f"Copied: {item.name} -> {dest}")
        else:
            shutil.copytree(item, dest, dirs_exist_ok=args.force)
            copied += 1
            print(f"Copied directory: {item.name} -> {dest}")

    print(f"Done. Copied {copied}, skipped {skipped}.")
    log_system_event(
        event="bootstrap claude workspace",
        command_summary="python3 scripts/bootstrap_claude_workspace.py",
        result="success",
        details={
            "output directory": args.out,
            "files created": copied,
            "files skipped": skipped,
            "force overwrite": args.force,
            "private data touched": "yes if existing workspace was overwritten" if args.force else "no",
            "mailbox-modifying actions": "none",
            "secrets logged": "no",
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
