# SecLog v0.1 — Design

Small, dependency-free CLI that appends timestamped notes to a plain-text
log. The repo's code artifact; nothing here touches BANDZ.

## Scope (v0.1)

    seclog add "msg"     append one line
    seclog tail [n]      last n lines, default 10
    seclog path          print the log path

Runs as `python3 seclog/seclog.py <cmd>`. No install step in v0.1.

## Storage

    $SECLOG_FILE, else ~/.local/share/seclog/seclog.log
    created on first add; parent directory created if absent

The default path never lands inside the repo — this repo is public.

## Line format

    <UTC ISO8601, seconds> | <message>

## Exit codes

    0 ok   1 bad usage   2 io error

## Non-goals (v0.1)

    no daemon, no rotation, no encryption, no network, no third-party deps
    UTC only; local-time handling is a v0.2 question

## Layout

    seclog/seclog.py        argparse + main()
    seclog/test_seclog.py   unittest, temp SECLOG_FILE per test
    seclog/README.md        one screen of usage

## Commits

    1 docs   seclog/DESIGN.md
    2 feat   seclog/seclog.py
    3 test   seclog/test_seclog.py        (push here — within 3)
    4 docs   seclog/README.md
