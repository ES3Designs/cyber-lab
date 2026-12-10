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
