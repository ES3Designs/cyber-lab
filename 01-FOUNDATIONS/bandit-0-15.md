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

## Level 3 → 4

Task: the password is in a hidden file inside `inhere/`.

Command:

    ls -la inhere
    cat inhere/...Hiding-From-You

What: dotfiles. A name beginning with `.` is hidden from `ls` by default;
`-a` includes them, `-A` includes all except `.` and `..`.

How found: `cd inhere && ls` printed nothing at all. An empty listing in
a directory that exists is the signal — either empty, or everything in
it is hidden. `ls -la` showed `...Hiding-From-You`. Password stored
locally, redacted here.

Why `ls` shows nothing: `ls` skips any entry whose name starts with `.`
unless `-a` or `-A` is given. The shell's own globbing has the same
rule — `*` does not match dotfiles, so `cat *` in that directory would
also have reported nothing.

Why `...Hiding-From-You` is safe to `cat`: leading dots carry no special
meaning to `cat` — no option parsing (unlike level 2's `--`) and no
stdin convention (unlike level 1's `-`). The token is a plain relative
path. Note `cat ...` would not work; the full name is required.

The trap: `cat *` and `ls` both look like they covered the directory.
Neither did. Silence read as "nothing here" is the failure mode.

Where it bites in a real system: hidden files are a standard persistence
and exfiltration location — `.ssh/authorized_keys`, `.bashrc`,
`.env`, `.git/config`. An audit that runs `ls` and reports a clean
directory has audited nothing. Same for `find` without `-name '.*'`.

Mitigation in a real system: use `ls -A` (not `-a`) so `.` and `..`
don't clutter output; enumerate with `find . -mindepth 1` rather than
globs; treat hidden-file presence as a review item, not an oddity. On
the defensive side, monitor writes to dotfiles in home directories.

Contrast with levels 1 and 2: three names that a shell or a program
interprets instead of reading literally — `-`, `--...`, `.`. Same
lesson, three parsers involved: cat's stdin, cat's options, ls's
visibility rule.

## Level 4 → 5

Task: the password is in the one human-readable file in `inhere/`.

Command:

    file ./*
    cat ./-file07

What: file type identification by magic bytes rather than extension.
`file` reads the leading bytes of each file and reports a description —
`data`, `ASCII text`, `Non-ISO extended-ASCII text`, and so on.

How found: `cd inhere && file ./*` prints ten lines, one per file.
Nine report `data` or non-ASCII text; `./-file07: ASCII text` is the
only human-readable one. `cat ./-file07` reads it. Password stored
locally, redacted here.

Why `./` on both commands: every name in the directory begins with `-`.
The glob was written `./*`, so every expansion already carries the
prefix, and `cat ./-file07` is anchored the same way — same hazard as
level 2, same fix, without needing `--`.

What `file` does not do: it does not trust the extension, and it does
not read the whole file. It reads leading bytes — the "magic" — and
matches them against a rule table. A PNG called `notes.txt` still
reports as PNG data.

Why the colon matters: `file` output is `<name>: <description>`. The
colon is the separator, and the description is not a filename. Two
misreads this session:

    file ./-file07: ASCII text
    file ./"ASCII text"

The first hands `file` three "paths" (`./-file07:`, `ASCII`, `text`);
the second tries to open a file literally named `ASCII text`. Correct
command is `cat ./-file07`.

Where it bites in a real system: `file` is how you triage an unknown
upload or an extracted archive before opening anything. Extension-based
checks are defeated by renaming; magic-byte checks are not. Pair it
with `find`:

    find . -type f -exec file {} +

An audit that filters by extension has not checked the file types.

Mitigation in a real system: gate uploads and archive extraction on
magic-byte detection, not the filename suffix. Treat `data` as opaque —
don't hand it to a parser; treat `ASCII text` as untrusted text, not as
safe. The level's "human-readable" filter is the lab's simplification,
not a security boundary.

Contrast with levels 1-3: those were about names the shell or a program
reinterprets. This level adds content interpreted independently of the
name. Name hazards and content hazards are separate layers.

## Level 5 → 6

Task: find one file in a tree of 20 `maybehereNN` directories, matching:
human-readable, 1033 bytes, not executable.

Command:

    find . -type f -size 1033c ! -executable -exec file {} \;
    cat ./maybehere07/.file2

What: `find` predicates filter the tree on metadata — size, type,
permissions — and `-exec` runs a command on each match, here `file`
for the human-readable check.

How found: `find . -type f -size 1033c ! -executable -exec file {} \;`
returns one line: `./maybehere07/.file2: ASCII text, with very long
lines (1000)`. `cat` reads it. Password stored locally, redacted here.

Why each predicate: `-type f` skips directories; `-size 1033c` — the
`c` suffix means bytes, without it `find` counts 512-byte blocks;
`! -executable` excludes any file with an execute bit; `-exec file {} \;`
filters the rest by magic bytes, not extension — same mechanism as
level 4.

Why the file is a dotfile: the match is `.file2`, hidden from `ls` in
`maybehere07`. `find` does not skip dotfiles the way a glob does —
level 3's trap, working in your favor here.

What the `(1000)` means: `file` is reporting a line-length property, not
the byte size. Size filtering was already done by `-size`. Read the
description as two facts: `ASCII text` (the type), `very long lines`
(a property of its content).

Where it bites in a real system: `find` with predicates is how you
triage a tree without opening every file — hunt for world-writable
scripts, SUID binaries, credential-looking sizes, recently modified
files. Wrong suffix on `-size` (`k` for 1kb blocks vs `c` for bytes)
is the classic silent miss; nothing errors, the filter just matches
nothing.

`-exec ... \;` vs `+`: `\;` runs the command once per file; `+` batches
files per command. `file` accepts multiple paths, so
`find ... -exec file {} +` is one process and faster. `\;` is the form
that always works for any single-file command.

Mitigation in a real system: don't rely on a single predicate to
identify a file — chain metadata and content checks. On the defensive
side, an audit that has to filter for "human-readable" was looking at
data, not config; treat the classes separately.

Contrast with levels 3-4: those were one directory and one file type.
This level scales the same checks across a tree — `find` is the
scaling tool. Name hazard (levels 1-2), visibility (level 3), content
(level 4), and now search (level 5).

## Level 6 → 7

Task: the password is somewhere on the server, in a file owned by user
`bandit7`, group `bandit6`, exactly 33 bytes.

Command:

    find / -type f -user bandit7 -group bandit6 -size 33c 2>/dev/null
    cat /var/lib/dpkg/info/bandit7.password

What: ownership as `find` predicates across the whole filesystem, with
`2>/dev/null` to silence the permission-denied noise from unreadable
directories.

How found: the first `find -size 33c` (no path) printed nothing — it
searched `.` only, and home has no 33-byte file. The full command
without redirect prints ~100 permission-denied lines and then one
match: `/var/lib/dpkg/info/bandit7.password`. With `2>/dev/null`, only
the match prints. Password stored locally, redacted here.

Why the path matters: `find` with no starting path defaults to `.` — a
silent miss, no error. The task says "somewhere on the server," which
means `/`.

Why the three predicates: `-user bandit7` and `-group bandit6` match
ownership metadata; `-size 33c` means 33 bytes (the `c` suffix, same
as level 5 — without it `find` counts 512-byte blocks). `-type f`
excludes directories and sockets that could share a size.

Why `2>/dev/null`: `find /` as bandit6 hits every directory it cannot
read — `/root`, `/proc/1/fd`, `/run/user/*` — and prints one
`Permission denied` line per hit. That's **stderr**, not a failure;
stdout still carries the match. The redirect separates the two streams.
Read without it (as this session did first), the match is buried in
noise but still printed — which is the evidence that the filter
worked.

The detour worth recording: `cat /home/bandit7` gives "Is a directory"
— bandit7's home is not the answer. The matching file lives in
`/var/lib/dpkg/info/`, where dpkg keeps per-package metadata on a real
system. A homedir assumption is wrong here; the ownership predicates
find it wherever it is.

Where it bites in a real system: `find /` is the standard triage sweep
for SUID binaries (`-perm -4000`), world-writable files (`-perm -0002`),
files owned by a decommissioned user (`-user olduser`), and recently
modified files (`-mtime -1`). Each is the same shape: a start path, a
type, one or two metadata predicates. The redirect trick is
mandatory in real runs — noise hides findings.

Mitigation in a real system: set `2>/dev/null` on any `find /`, or
better, `-prune` the pseudo-filesystems you don't want walked
(`-path /proc -prune -o ... -print`). The permission-denied list is
itself diagnostic — it names the directories your audit user cannot
read.

Contrast with level 5: same `-size c` filter, but the search scope
moved from one directory to the whole filesystem, and the predicates
became ownership rather than permissions. Level 5 taught the tool;
level 6 teaches the scope.

## Level 7 → 8

Task: the password is on the line containing the word `millionth` in
`data.txt`.

Command:

    grep millionth data.txt

What: content search in a single file. `grep` streams the file line by
line and prints every line matching the pattern — the whole line, not
just the match.

How found: `ls -la` shows `data.txt` at 4,184,396 bytes, owned
`bandit8:bandit7`. `grep millionth data.txt` returns one line; the
password is on it. No `cat` needed — grep prints the line. Password
stored locally, redacted here.

Why not `cat`: 4MB is roughly a hundred thousand lines. `cat` dumps all
of it to the terminal and the one answer scrolls out of reach. `wc -l`
sizes the file first — no content printed — then the search tool reads
it and prints only the hits.

What grep prints: the entire matching line. `-o` would print only the
matched text (`millionth`); `-n` prefixes the line number; `-l` prints
the filename only. Default is whole line, which is what this level
needs — the password is elsewhere on that line.

Stopping early: `-m 1` exits after the first match. On a file this
size it's microseconds either way; worth knowing for large logs where
the match is near the top.

Where it bites in a real system: `grep` is the first pass over logs —
an IP, a session id, a username. Pair with `-r` to recurse a tree, `-i`
to ignore case, `-F` when the pattern has regex metacharacters (dots in
an IP, brackets in a timestamp). `grep -r --include='*.log' 'term' .`
is the common audit shape.

Ownership note: the file is `bandit8`-owned, `bandit7`-group, mode
`-rw-r-----` — the level 1 pattern. Each level's password file is
readable by the current user via group membership, never world-readable.

Contrast with level 6: that was `find` — metadata, whole filesystem,
no content read. This is `grep` — content, one known file. `find`
narrows the set of files; `grep` narrows the lines inside them. They
compose: `find . -type f -exec grep -l term {} +` searches content
across an unknown set of files.

## Level 8 → 9

Task: the password is the one line in `data.txt` that appears exactly
once; every other line appears many times.

Command:

    sort data.txt | uniq -u

What: frequency filtering. `sort` orders the lines so identical ones
become adjacent; `uniq -u` prints only lines that occur once.

How found: `ls -la` shows `data.txt` at 33,033 bytes, owned
`bandit9:bandit8`. `sort data.txt | uniq -u` prints a single line; the
password is on it. Password stored locally, redacted here.

Why `sort` first: `uniq` compares each line only with the line
immediately before it. Unsorted input has duplicates scattered apart,
so `uniq -u data.txt` alone would print nearly every line — including
the real answer buried in noise. `sort` puts equal lines next to each
other, and then `uniq` can count runs.

Why `-u`: default `uniq` prints one copy of each run (dedupe).
`-u` prints only runs of length one — the outliers. `-d` is the
opposite, runs that repeat.

The pipe: `sort` writes to stdout, `uniq` reads stdin. Nothing is
written to disk — one pass, no temp files.

Seeing the counts: `sort data.txt | uniq -c | sort -n | head -3` shows
the rarest lines with their counts — 1 for the answer, thousands for
the decoys. Not needed for the level; the way to confirm an outlier is
an outlier and not the first line you happened to print.

Where it bites in a real system: the same three-command shape handles
log triage — sort and count to find rare events, find repeated lines to
spot duplicates or replay attacks. `uniq` without `sort` is the classic
mistake: it looks like it worked (some output) and silently ignores all
non-adjacent duplicates.

Dupe vs unique: for access logs, `sort | uniq -c | sort -n | tail` shows
the loudest repeated values (top talkers). `| head` shows the outliers —
values seen once. Which end of the distribution matters depends on the
question.

Contrast with level 7: `grep` selects by content pattern — one known
term. This selects by frequency — no term known, the answer is the
statistical outlier. Different filtering axes over the same kind of
text file.

## Level 9 → 10

Task: the password is in `data.txt` — a binary file. It is the one
human-readable line, padded with `=` characters.

Command:

    strings data.txt | grep '=='

What: pulling printable text out of a binary file. `strings` prints
runs of printable characters (4+ by default) and drops everything
non-printable; `grep '=='` keeps only the padded line.

How found: `ls -la` shows a `data.txt` at 19,382 bytes owned
`bandit10:bandit9` (a different file from level 8's `data.txt`).
`strings data.txt` dumps every printable run. `grep '=='` narrows to
five lines: `========== the`, `==T]`, `========== password`,
`========== is`, `========== <password>`. Four carry the `==========`
padding and spell the sentence out as fragments, split by
non-printable bytes; `==T]` is a false positive. The long `==========`
run identifies the answer line. Password stored locally, redacted
here.

Why `strings`: `data.txt` is binary — `cat` would write raw bytes to
the terminal and bury the readable line in control characters.
`strings` filters for printable sequences, so only text survives. On
a real binary (compiled executable, memory dump) this is the way to
pull strings out without a disassembler — flags, URLs, error messages.

Why the pipe: `strings data.txt | grep '=='` sends `strings` stdout
into `grep` stdin; `grep` then filters by pattern. Without the pipe,
`strings data.txt grep '=='` passes `grep` and `==` to `strings` as
filenames — `strings: 'grep': No such file`. The pipe is what makes
`grep` a command instead of an argument.

Why `grep '=='`: the target line is padded with `=` to a fixed width —
a common way to make a hidden string visually distinctive in a dump.
The match also catches a short false positive (`==T]`); the long
padding run is the tell.

Where it bites in a real system: same shape for strings inside
binaries — leaked credentials in compiled artifacts, hardcoded API
keys in ELF files, secrets in firmware images. `strings` is
first-pass triage before real reversing.

## Level 10 → 11

Task: the password is in `data.txt` — base64-encoded text.

Command:

    base64 -d data.txt

What: base64 decoding. The file is ASCII text that decodes to the
password line, possibly with a prefix like "The password is ...".

How found: `ls -la` shows a `data.txt` at 69 bytes owned
`bandit11:bandit10` — small, and textual, unlike level 9's 19KB
binary. `base64 -d data.txt` writes the original bytes to stdout;
the password is on the decoded line. Password stored locally,
redacted here.

Why base64 is not encryption: it is a transport encoding — binary
represented as 64 printable characters so it survives text-only
channels (email, JSON, config files). Anyone can decode it; no key,
no secret. Seeing a `==` or `=` padding at the end of a blob is the
tell it's base64.

Why `-d`: `base64` defaults to encode. `-d` flips it to decode. The
opposite of what you'd expect if you think of the tool as an encoder
first — the flag is named for the direction you're asking for.

Where it bites in a real system: base64-wrapped secrets in configs,
HTTP Basic auth headers, JWTs (payload is base64url, not encrypted),
embedded blobs in logs. A string that looks random but is all
base64-alphabet characters is often a base64-encoded credential —
`base64 -d` reveals it in one command.

## Level 11 → 12

Task: the password is in `data.txt`, encoded with ROT13.

Command:

    cat data.txt | tr 'A-Za-z' 'N-ZA-Mn-za-m'

What: ROT13 — a Caesar shift of 13 on letters. `tr` translates each
character in the first set to the character in the same position in
the second set.

How found: `ls -la` shows a `data.txt` at 49 bytes owned
`bandit12:bandit11`. `cat data.txt` shows a short line of garbled
text — letters shifted, digits and punctuation intact, which is the
tell for a Caesar-family cipher. `tr 'A-Za-z' 'N-ZA-Mn-za-m'` shifts
A→N, B→O, ..., Z→M (wrapping) and the same for lowercase; the line
decodes to the password. Password stored locally, redacted here.

Why the two sets: `'A-Za-z'` is the input alphabet; `'N-ZA-Mn-za-m'`
is the same 52 characters rotated 13 positions. `tr` maps position
to position — A (pos 1) → N, M (pos 13) → Z, N (pos 14) → A. The
wrap is written out explicitly in the set; `tr` has no "rotate"
operator.

Why no `-d`: ROT13 is its own inverse — shifting 13 twice lands back
on the original (13 + 13 = 26). One command both encodes and decodes.
That's a property of the shift, not a flag.

Why it's not encryption: ROT13 is a puzzle encoding. The key is fixed
and public, the alphabet is 26 letters, and any frequency analysis
breaks it instantly. Same family as level 10's base64 — obscurity,
not secrecy. Real ciphers need a key.

Where it bites in a real system: Caesar shifts show up in obfuscated
malware configs, CTF challenges, and "hiding" strings in scripts —
never as real protection. If you see a blob where only letters are
shifted and digits/punctuation are untouched, try a shift; ROT13 is
the first one to check.

## Level 12 → 13

Task: `data.txt` is a hexdump of a file that has been compressed,
archived, compressed, archived... repeatedly. Reverse the chain until
plaintext.

Commands (in order):

    mktemp -d
    cd /tmp/tmp.fWt17AW53q
    cp ~/data.txt .
    xxd -r data.txt > data.bin
    file data.bin          # gzip
    zcat data.bin > data2
    file data2             # bzip2
    bzcat data2 > data3
    file data3             # gzip
    zcat data3 > data4
    file data4             # tar
    tar xf data4           # -> data5.bin
    file data5.bin         # tar
    tar xf data5.bin       # -> data6.bin
    file data6.bin         # bzip2
    bzcat data6.bin > data7
    file data7             # tar
    tar xf data7           # -> data8.bin
    file data8.bin         # gzip
    zcat data8.bin         # "The password is ..."

What: reversing a repeated encoding chain — hexdump reversal
(`xxd -r`), decompression (`zcat` / `bzcat`), archive extraction
(`tar xf`), each stage's format named by `file`.

How found: `ls -la` shows `data.txt` at 2,646 bytes, readable text
that looks like a hexdump. Home is read-only, so `mktemp -d` gives a
writable scratch dir. Each stage: `file` names the format, the
matching decompressor writes the next, repeat. Ten stages. Password
stored locally, redacted here.

Why `file` at every step: the chain is not labeled. Each stage's
format is only knowable from the bytes — `file` reads magic bytes
(gzip's `1f 8b`, bzip2's `BZh`, tar's `ustar` at offset 257). Guess
fails; inspect, then decompress.

Why `xxd -r`: `xxd` produces a hexdump by default; `-r` reverses
it — hexdump text back to raw bytes.

Why `zcat` / `bzcat`: decompress to stdout. `zcat` for gzip, `bzcat`
for bzip2. `gunzip` / `bunzip2` write a file with a derived name;
stdout plus `>` lets us name the next stage ourselves.

Why `tar xf`: extract from archive file — `x` extract, `f` archive
file follows. Members keep their stored names (`data5.bin`,
`data6.bin`, `data8.bin`), not names we choose.

Where it bites in a real system: nested encodings are a common
exfiltration and malware-delivery pattern — base64 + gzip in a config
blob, gzip'd ELF inside a tar, double-encoded payloads. `file` before
you decompress, and `xxd -r` for hex, are the first-pass triage a
malware analyst runs. Layers are not security — they are obfuscation,
fully reversible with stdlib tools and no key.

## Level 13 → 14

### Concept

SSH private-key authentication. bandit13's home holds `sshkey.private`,
a private key belonging to bandit14. Possession of the key is the
credential: `ssh -i sshkey.private bandit14@host` authenticates as
bandit14 with no password, and the password sits at
`/etc/bandit_pass/bandit14` as at every level.

Two constraints shape this level:

- The key is group-readable: `-rw-r----- bandit14 bandit13`. That is
  the intended path — bandit13 can read bandit14's key.
- OverTheWire blocks SSH to `localhost` from a wargame box (HINT,
  point 3). The key has to leave the box and be used from the local
  machine. `ssh -i sshkey.private bandit14@localhost` fails.

### How it was observed

On bandit13:

    ls -la
    # sshkey.private  -rw-r----- bandit14 bandit13  2602 bytes
    cat HINT
    # "prevents logging in from one level to another via localhost"

`umask sshkey.private` was tried first and failed: umask is the shell
builtin that sets the creation mask for new files (octal, e.g. `umask
077`); it cannot change an existing file. chmod is the tool.

The first scp attempt failed: a stray Esc landed in the password
prompt (`^[`) and the server refused the password. Esc is not data —
retype the password clean.

The chain from the local machine:

    exit
    cd ~
    scp -P 2220 bandit13@bandit.labs.overthewire.org:~/sshkey.private .
    chmod 600 sshkey.private
    ssh -i sshkey.private bandit14@bandit.labs.overthewire.org -p 2220
    cat /etc/bandit_pass/bandit14

`exit` leaves bandit13; `cd ~` keeps the key out of the repo. scp =
secure copy over SSH; `-P 2220` is the remote port (uppercase for scp,
ssh uses lowercase `-p`); the trailing `.` is the local target. chmod
600 = owner read/write only; the ssh client refuses a private key other
users can read. `-i` selects the identity file; `-p 2220` is the port.
Password stored in `.bandit-passes.local`, not pasted anywhere.

### Fix / mitigation

A private key readable by another account is a credential leak: whoever
reads the key becomes the key's owner. Fix: key files owned by the user
and mode 0600 (`-rw-------`), never group- or world-readable, and not
left on hosts where other users have shell access. The loopback block
is an operator-side control, not a security fix — it stops one box
being used as a pivot; the documented path is off-box use.

## Level 14 → 15

### Concept

Talking to a network service. The password for bandit15 is not in a
file — it is what a TCP service listening on `localhost:30000` returns
when you submit the current level's password. The tool is `nc`
(netcat): a raw TCP client that opens a connection and shuttles stdin
and stdout over it.

This is the first level whose data lives behind a service rather than
at a filesystem path. "Where is the password" gains a second answer:
behind a socket, reachable with a client.

### How it was observed

On bandit14, confirm a client exists:

    which nc telnet
    # /usr/bin/nc  /usr/bin/telnet

Connect:

    nc localhost 30000

`nc` opens a TCP connection to port 30000 on the same box and waits.
There is no banner and no prompt — the screen just sits there. That is
not a hang: `nc` is reading stdin. The first attempt was killed with
Ctrl-C before typing anything — the wrong read of the silence.

Retype:

    nc localhost 30000
    # <type bandit14 password, Enter>
    # <service returns the bandit15 password>

The password goes in as plaintext, one line; the service replies with
the next level's password and closes. Stored in
`.bandit-passes.local` — 15 entries; `grep -c ''` reads 15. Not pasted
here or into chat.

What each piece does: `localhost` is the target host — this same box,
so the service is not exposed off-host; `30000` is the port; `nc` is
the raw TCP client, no framing beyond what you type. `which` prints
the path of each command if it is on PATH — the check that the client
is installed before reaching for it.

### Fix / mitigation

A service that accepts a password and returns a credential is a
credential oracle: anything that can connect and guess becomes a
reader. Binding to `localhost` is a boundary, not authentication — on
a shared host any local user can reach it, and the port is the only
secret. In a real system: do not expose services whose whole job is to
hand out secrets; if one must exist, put real authentication in front
of it and encrypt the transport. A plaintext password over loopback is
still a plaintext password on the wire and in process memory.
