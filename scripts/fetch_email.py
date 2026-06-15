#!/usr/bin/env python3
from __future__ import annotations

from argparse import ArgumentParser
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from skip_workbench.cli import fetch_impl, log_cli_result


def main() -> int:
    parser = ArgumentParser(description="Fetch Yahoo email into the archive")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--since", type=str, default=None)
    args = parser.parse_args()
    result = fetch_impl(args.limit, args.since)
    log_cli_result("fetch", args, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
