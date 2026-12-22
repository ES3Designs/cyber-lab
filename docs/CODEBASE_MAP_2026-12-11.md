# Cyber-Lab — Codebase Map

Date: 2026-12-11; updated 2026-12-15. Companion to TURNOVER_2026-12-15.md.
Supersedes the "no code exists" note in TURNOVER_2026-12-10.md.

## Layout

    00-ROADMAP.md
    01-FOUNDATIONS/bandit-0-15.md     levels 0-14 written up
    seclog/                            the repo's only code
    docs/RELATIONSHIP_GUIDE.md         rhythm (read first)
    docs/TURNOVER_2026-12-10.md        superseded, kept as history
    docs/TURNOVER_2026-12-11.md
    docs/TURNOVER_2026-12-14.md
    docs/TURNOVER_2026-12-15.md
    docs/CODEBASE_MAP_2026-12-11.md    this file

## seclog/

    seclog/seclog.py        CLI, ~1.5kb, stdlib only
    seclog/test_seclog.py   6 unittest cases, temp SECLOG_FILE per test
    seclog/DESIGN.md        scope, storage, line format, exit codes
    seclog/README.md        usage

## Entry points

    python3 seclog/seclog.py add "msg"
    python3 seclog/seclog.py tail [n]
    python3 seclog/seclog.py path
    python3 -m unittest discover -s seclog -p 'test_*.py' -v

## Data flow

    main() → argparse → cmd_add / cmd_tail / cmd_path
    log_path(): $SECLOG_FILE, else ~/.local/share/seclog/seclog.log
    cmd_add: mkdir parents, append "<utc-iso-seconds> | <msg>"
    exit: 0 ok, 1 bad usage, 2 io error

## Constraints that shaped it

    stdlib only — clone and run, no install step
    default log outside the repo — public repo, no user data in git
    UTC only — local time is a v0.2 question

## Not built

    no rotation, no encryption, no network, no daemon, no packaging
    no dotfile concerns, no config file — env var only

## Reading order for a fresh thread

    RELATIONSHIP_GUIDE.md → TURNOVER_2026-12-15.md → this file
