#!/usr/bin/env python3
from __future__ import annotations

from argparse import ArgumentParser
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from skip_workbench.cli import export_new_impl, log_cli_result


def main() -> int:
    parser = ArgumentParser(description="Export unprocessed messages for agents")
    parser.add_argument("--max-body-chars", type=int, default=None)
    args = parser.parse_args()
    result = export_new_impl(args.max_body_chars)
    log_cli_result("export-new", args, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
