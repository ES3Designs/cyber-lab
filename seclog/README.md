# SecLog v0.1

Dependency-free CLI that appends timestamped notes to a plain-text log.
The code artifact for this public learning repo. Stdlib only.

Design: DESIGN.md in this folder.

## Usage

    python3 seclog/seclog.py add "first note"
    python3 seclog/seclog.py tail
    python3 seclog/seclog.py tail 25
    python3 seclog/seclog.py path

## Log location

    $SECLOG_FILE if set
    else ~/.local/share/seclog/seclog.log

The default path never lands inside this repo. `add` creates the parent
directory on first write.

## Line format

    <UTC ISO8601, seconds> | <message>

Example:

    2026-12-10T22:14:03Z | first note

## Exit codes

    0 ok   1 bad usage   2 io error

## Tests

    python3 -m unittest discover -s seclog -p 'test_*.py' -v

Six cases; each runs against a temp `SECLOG_FILE`.

## Non-goals (v0.1)

No daemon, rotation, encryption, network, or third-party deps. UTC only;
local-time handling is a v0.2 question.
