# Bandit 0–15

Write-ups per level. Shape: what / how found / why it worked or what
would mitigate in a real system. Passwords redacted — see
`.bandit-passes.local` (gitignored).

## Level 0 → 1

Task: read `readme` in the home directory.

Commands:

    ls
    cat readme

What: enumerating a directory and reading a file as the owning user.

How found: `ls` lists home directory contents; `readme` is present;
`cat` writes file bytes to stdout. Password stored locally, not here.

Why it worked: `bandit0` owns the home directory and the file, so
standard Unix discretionary access control (owner read) applies. `cat`
is read-only; nothing was bypassed.

What the login banner teaches — real security controls on this shared
host, worth reading twice:

- Write access to home directories is disabled for players. Read-only
  home limits blast radius if an account is compromised.
- `/tmp` read is disabled and guessable names are culled. The shared
  `/tmp` world-readable default is a real attack surface (listing other
  users' files, symlink races); this closes it. `mktemp -d` gives a
  random working directory.
- `/proc` is restricted — prevents reading other users' command lines,
  environment variables, and open file descriptors.
- ASLR is off — deliberate, for the binary-exploitation levels later in
  the wargame. Not a default you'd want on a real host.
- Network access is firewalled for most levels.
## Level 1 → 2

Task: read a file named `-` in the home directory.

Command:

    cat ./-

What: reading a file whose name collides with `cat`'s stdin
convention.

How found: `ls -la` shows one file, `-`. `cat ./-` opens it by
explicit path. Password stored locally, redacted here.

Why the file is named `-`: bandit2 owns it; bandit1 is in group
`bandit1` with read permission — `-rw-r-----  1 bandit2 bandit1`.
Each level's password file is owned by the next user, readable by the
current one. The design demonstrates Unix group-based read access.

Why `./-` disambiguates: the shell passes `./-` to `cat` as an argv
entry. `cat` opens that path literally — it never inspects the leading
`-` for flag meaning, and `./-` is not `-`. The `./` also anchors the
path to the current directory.

Why `--` does NOT help: the intuitive fix, `cat -- -`, also hangs.
`--` ends *option* parsing — a filename like `-f` becomes an operand
instead of a flag. But a lone `-` is not being parsed as an option; it
is `cat`'s own FILE value meaning "read stdin." `--` has no effect on
that. Observed: `cat -- -` blocked until Ctrl-D, same as `cat -`.

Correct forms for a dash-filename:

    cat ./-              # explicit relative path
    cat ~/-              # explicit absolute path after ~ expansion

What `--` IS for: filenames that would otherwise parse as flags.
`cat -- -f` opens a file named `-f`, because `--` stops `-f` from being
read as an option. Just not the lone-dash case.

Mitigation in a real system: filenames starting with `-` are legal but
hazardous — they collide with both option and stdin conventions.
Safer to refuse to create them: naming conventions plus input
validation on any user-supplied filename (upload, archive extraction,
generated files). When forced to handle one, an explicit path
(`./`, `~/`, absolute) is the reliable form.


## Level 2 → 3

Task: read a file whose name contains spaces and begins with two dashes,
in the home directory.

Command:

    cat -- "--spaces in this filename--"

What: a filename with two independent hazards — literal spaces, and a
leading `--` that option parsers read as a long-option prefix. Quoting
alone fixes the first and not the second.

How found: `ls` shows one file, `--spaces in this filename--`. A bare
`cat --spaces in this filename--` fails as an unrecognized option; the
quoted form `cat "--spaces in this filename--"` fails the same way. The
password came out only after `--` ended option parsing. Stored locally,
redacted here.

Why quoting alone fails: the shell strips the quotes before `cat` runs.
`cat` receives one argv entry, `--spaces in this filename--`, and its
own option parser — not the shell — reads the leading `--` as a long
option. Quoting protects word splitting, not option parsing.

Why `--` works here: it ends `cat`'s option parsing, so the next token
is an operand even though it starts with `-`. Contrast level 1: there
`--` changed nothing, because a lone `-` is `cat`'s own FILE value
meaning stdin, never an option. `--` matters exactly when the token
would otherwise parse as an option.

Why `./` also works: `cat ./--spaces\ in\ this\ filename--` — the `./`
prefix means the token no longer starts with `-`, so no option parsing
is possible and quoting handles the spaces.

Why tab-completion doesn't save you: Tab yields
`--spaces\ in\ this\ filename--`, escaped spaces, still leading `--`.
The command still fails. The Tab habit this repo's first level 2 draft
praised is exactly what this file punishes.

Where it bites in a script: `f="--spaces in this filename--"` then
`cat "$f"` still fails; quotes survive expansion but the token still
starts with `--`. The script form is `cat -- "$f"`. Quoting expansions
is necessary, not sufficient, once user-supplied names can start with
`-`.

Mitigation in a real system: reject leading `-` in generated or
uploaded filenames; when forced to handle one, put `--` before operands
(`cat -- "$f"`) or anchor the path (`./`, absolute). Naming rules and
input validation remove the class; `--` defends each instance.

Correction: the first version of this section named the file
`spaces in this filename` and gave the quoted name as the command. Both
were wrong — the real name has leading `--`, and quoting alone fails.
The commit that carries this text is the correction.
