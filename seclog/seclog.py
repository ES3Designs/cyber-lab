#!/usr/bin/env python3
"""seclog v0.1 - append timestamped notes to a plain-text log."""
import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


def log_path():
    env = os.environ.get("SECLOG_FILE")
    if env:
        return Path(env)
    return Path.home() / ".local" / "share" / "seclog" / "seclog.log"


def cmd_add(msg):
    p = log_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with p.open("a", encoding="utf-8") as f:
        f.write(f"{stamp} | {msg}\n")
    return 0


def cmd_tail(n):
    p = log_path()
    if not p.exists():
        return 0
    lines = p.read_text(encoding="utf-8").splitlines()
    for line in lines[-n:]:
        print(line)
    return 0


def cmd_path():
    print(log_path())
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="seclog")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("msg")
    t = sub.add_parser("tail")
    t.add_argument("n", nargs="?", type=int, default=10)
    sub.add_parser("path")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "add":
            return cmd_add(args.msg)
        if args.cmd == "tail":
            return cmd_tail(args.n)
        if args.cmd == "path":
            return cmd_path()
    except OSError as e:
        print(f"seclog: {e}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
