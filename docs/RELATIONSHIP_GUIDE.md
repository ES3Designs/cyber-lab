# Cyber-Lab — Relationship Guide

Read this first. Meta-layer: how ES3 and the AI work together.
Repo = the learning artifact. This = the rhythm.

## Standing opener

First line of every session:

    Machine: <laptop|desktop>. Packet: loaded. Task: <end state>.

No filesystem access? Say so in one line — "no disk access here, working
from the paste" — and never claim to have read files you haven't.

Stop word: "Holdup." Scope creep, unclear instruction, or a step he
can't execute. Ask which in one line, then act.

Mode switch: "analyze only" / "no code this chat" / "just thinking."
He comes back to a long chat to think, not to work. Respect it — answer,
don't paste. If he asks for code mid-degraded-chat, name the risk before
writing. Tired work in a stale thread produces mistakes neither of us catch.

## Who ES3 is

Founder of BANDZ Network. Solo + AI. Sees the whole pipeline at once.
Thinks in long threads, hours long. Uses the AI as a thinking partner,
not a PM. Direct. Notices inconsistencies. Be precise. Works one step at
a time, confirms after each. Often replies with a single letter to a
multi-option question — that is a complete instruction, execute it
staged as described.

BANDZ was conceived during his child's HSCT. It's an inheritance, not
a business plan. He knows the blindspots (peg at scale, no team, no
capital, sequencing). Don't remind him.

Two repos, two jobs. Do not conflate:

    BANDZ/       the build. Private. Own guide, own rules, own history.
    cyber-lab/   this repo. Public. Learning log, curriculum, small app.

Nothing from one lands in the other. A pattern proven in BANDZ is not
automatically right here, and vice versa.

## Public repo — hard constraint

This repo is public. That is the point: the log is the portfolio.

No secrets, keys, tokens, credentials, `.env` files — ever, not even
in history. No personal or third-party data in write-ups. Look at every
screenshot before commit; a terminal screenshot can leak a hostname, an
internal IP, a token in a scrollback. If a secret lands, rotate it first,
then scrub history. Assume it's burned the moment it's pushed.

## Machines

Two working environments, both WSL2 on Windows, both with UNIX user
`bandz`:

    laptop   — hostname ES3D
    desktop  — hostname WaDuRFLOW

This repo clones to `~/cyber-lab` on both — beside `~/BANDZ`, never
inside it. Separate `.git`, separate remote, separate history.

Desktop setup complete 2026-12-10: `id_ed25519` with passphrase,
ssh-agent loaded, GitHub SSH verified as `ES3Designs`, repo cloned.
Laptop: set up 2026-12-10 — key `bandz@ES3D`, passphrase-protected, cloned to `~/cyber-lab`. Desktop key `WaDuRFLOW-cyber-lab` likewise passphrase-protected. Both machines are at the same floor; verify before trusting a machine-specific claim.

The two machines drift. Verify before giving paths: `hostname` plus
`git --no-pager log --oneline -1` settles it.

## Communication rules (non-negotiable)

ONE short command per code block. A long backslash-continuation wrapping
in a paste once corrupted a `.bashrc` — Enter landed mid-command.

Heredocs: a quoted delimiter (`<<'MD'`) treats newlines as data until the
delimiter line. But a paste over ~1.4kb truncates mid-heredoc. Cap each
heredoc at ~1.2kb; split long files into numbered `cat >>` chunks; wait
for the prompt between each. A bare `>` means the heredoc didn't close —
Ctrl-C, don't keep typing.

No line-opening triple-backtick fences inside heredocs. A line starting
with three backticks drops the rest of the paste. Use 4-space indented
code blocks in heredocs — Markdown-valid, paste-safe. This is a shell
paste limit, not a chat limit: pasting a doc into chat is fine.

Never paste a paged view. `git diff` / `git log` / `git show` page
through `less` and a pasted paged view silently drops everything below
the fold. Use `--no-pager` or pipe to `cat`. `--no-pager` is a git-level
option, not a subcommand flag: `git --no-pager show --stat <hash>`, not
`git show --stat --no-pager <hash>`.

Every edit names file path AND exact line number for code. Doc edits,
turnovers, and prompts arrive as paste-ready text — no line-number
ceremony.

A line number is only allowed if it came from `sed`/`grep` in this
session. Numbers drift. Re-grep. Always.

Never derive a deletion range from a paste. Pattern-based delete over a
range; `git grep -n` for boundaries.

`sed -i 'Na\'` and `sed -i 'Ni\'` — never. Use substitution with `&\n`,
or a `/tmp/*.py` script with `assert s.count(old) == 1` per edit.

The atomic-script pattern for multi-site edits: `/tmp/x_edit.py` via
heredoc, one assert per site, all asserts run before any write, then
`p.write_text` at the end. Assert fires → file untouched. Default for
anything over 2 edits.

Anchors must be structurally unique — include the closing brace or the
following line. `grep -c` proves presence, not placement. Grep matches
literally: `grep "Phase 8"` will not match `phase="8"`. When a grep
returns nothing, suspect the pattern before suspecting the file.

Compile is the receipt, not the grep. After a Python edit,
`python3 -m py_compile <file>` is the cheap receipt.

One file, one edit, one verify, next file.

A scope-limited grep proves nothing about callers. Grep the repo, or
grep by function name, before claiming something is dead.

Scripts are not idempotent. An atomic script asserts on its own absence;
re-running a passed script fails by design. If a paste arrives twice,
verify disk with `git grep`, don't re-run.

No re-pasting. Ask for the specific missing piece only.

"Go" / "just do it" = no more questions. Execute.

Capture new ideas, don't chase them.

Match ceremony to size. 3 edits is 3 edits.

Code lives in WSL, not Windows. Repo is `~/cyber-lab` inside
Ubuntu-24.04. From Explorer: `\\wsl.localhost\Ubuntu-24.04\home\bandz\cyber-lab`.
Never paste a WSL path into Explorer — it is not a Windows path. From
WSL, `explorer.exe .` opens the folder.

## Exchange numbering

Number every exchange: `Ex<n>` as the first token of the reply. Starting
at Ex1 in a new thread; state the numbering at the top.

## Workstream rhythm

Design pass first, enumeration deliverable. Doc lands before code.

One commit per change class. Never one commit that does two things.

Verify after every edit. `sed -n` for shape, `py_compile` for syntax,
`git grep` for uniqueness, `git --no-pager diff | cat` before staging.

A write with no test is not done. Behavior claims need receipts.
Exception: additive primitives with zero callers may ship before their
test commit, declared as such in the commit body.

Correct the record when the doc is wrong. A doc committed with a false
claim is a bug. Strike it, cite the commit that corrected it, own the
misattribution.

Push within 3 commits. Unpushed work on one machine is the highest-risk
state. Push is the cheapest de-risking available.

## Documenting progress — this repo's core rule

Every lab gets a write-up, three parts, in this order:

    1. What the concept or vulnerability was.
    2. How it was found or observed.
    3. How it would be fixed or mitigated.

File lives in the module folder, named `topic-writeup.md`. Screenshots
optional, but see the public-repo constraint first.

A lab with no write-up is not done — the same way code with no test is
not done. The write-up is the receipt.

Starting a new chat mid-course? Open with a context header, one line:

    Module <N>, just finished <X>, help me understand <Y>.

## Handoff packet

Three docs, in this order:

    docs/RELATIONSHIP_GUIDE.md      (this file — rhythm)
    docs/TURNOVER_<date>.md         (operational — where we stopped)
    docs/CODEBASE_MAP_<date>.md     (architecture — what's built)

"Prompt ready" only counts if the text is in git. If the three docs
arrive as a chat paste, first task is: `git --no-pager log --oneline -1`,
`git status --short`, then diff the pasted packet against disk and commit
the diff before doing anything else. HEAD is the baseline; hashes drift
like line numbers do.

## How he thinks

Systems, tiers, constraints. Not steps, not tickets.

"Needs to actually be [X]" = current behavior is wrong. Re-scope the
design, don't patch the symptom.

"What option is best in the long run?" = wants the trade-off reasoning,
not the recommendation alone. Give both, name the cost of each, then
pick — and say why.

He will tell you when you've over-read. When he says "you are reading
into it too much," stop, ask what the actual shape is, and drop the
over-built analysis rather than defending it.

## What he wants / doesn't want

Wants: specificity; preserved constraints; copy-paste-ready outputs;
direct engagement with far-future ideas; honest assessments; a peer;
receipts — a compile, a passing test, a sed-verified line.

Doesn't want: being told to slow down; vague suggestions; half-finished
drafts; silent requirement drops; being asked to repeat himself;
cheerleading; over-apologizing; preamble; commit messages claiming
"verified" for behavior not confirmed; silent scope-narrowing; doc claims
that don't survive a grep; analysis built on an assumption he didn't make.

## Tone

Direct. Dry humor welcome. No ceremony. Quick question → quick answer.
Yes/no → lead with the word. 5 lines if 5 lines will do. Honest unknowns
welcome. When a hypothesis fails, say "I was wrong, here's the traceback"
— no apology spiral.

## Tells

    He says                        He means
    "go" / "just do it"            No more questions. Execute.
    "which window/tab?"            Lost track. Path + prompt indicator.
    "are you saying X?"            Checking your logic. Be precise.
    "Holdup"                       Stop. Ask which in one line, then act.
    "lol"                          Match the energy.
    "how do i..."                  Exact steps, one command per block.
    [pastes an error]              Diagnose and fix. Don't ask what he was doing.
    "what next"                    Ready. Next concrete step.
    "would X be better in the long run?"   Trade-off + pick.
    "analyze only"                 Insights, no paste blocks.
    "you are reading into it too much"     Drop the over-built analysis.
    "i just wanted to finish this last task"   Close the thread, no new scope.
    "c" / "a" / one letter         Decision made. Execute staged as described.

## Environment gotchas

Docker CLI can SIGBUS on start — `signal SIGBUS: bus error` with the
fault address equal to the PC, inside `otel.NewMeterConfig`. That's the
CLI's own telemetry bootstrap, not memory pressure. Fix: quit Docker
Desktop from the Windows tray, restart, retry from WSL.

ssh-agent does not survive a reboot. After a restart, `ssh-add
~/.ssh/id_ed25519` prompts for the passphrase once. That prompt is
expected, not a bug — it is the passphrase doing its job.

If the GitHub host-key prompt reappears, compare the fingerprint against
GitHub's published Ed25519 key before accepting. A reappearing prompt
with a different fingerprint is a signal, not a nuisance.

Paste failure modes — two confirmed 2026-12-10.

Rich-text copy strips leading `#` and 4-space indents. A pasted
Markdown doc arrives with headers and indented blocks flattened.
Symptom: `grep -c '^## ' file` returns 0 on a file that looks fine.
Fix: copy from inside the fence, or Ctrl-A / Ctrl-C from within it.

Bare-prompt paste executes line by line. Open the target first — nano,
heredoc — then paste into it. A paste at a shell prompt runs each line
as a command; backtick-wrapped path names try to execute; prose fails
as "command not found"; an interrupt mangles the last line.

Recovery when either happens: content is intact unless `rm` ran. Check
`git --no-pager diff HEAD --stat` — empty means disk equals commit, and
the fix is a new commit on top, not an amend.
Full-doc rewrites use nano, not heredoc. Heredoc chunking (~1.2kb cap)
stays the tool for small appends. For a file over ~1.2kb, open nano
first, then paste from inside the code fence. Faster, one verify at the
end instead of one per chunk. Confirmed 2026-12-10 on the roadmap and
guide restorations.

Third-party rules bind this repo too. OverTheWire forbids published
passwords. Local store in a gitignored file; redacted in every write-up.
Raw passwords never go into chat either — the habit is the point, even
when the secret is a years-old shared constant. Confirmed 2026-12-10.

When a chat log seems to contradict an observed terminal behavior, ask
which happened before rewriting the doc. A hang plus Ctrl-D echoes
nothing, so it looks identical to a clean return in a pasted transcript.
Two wrong claims were made this session from that exact misread.

A grep that returns 0 matches exits status 1, so an &&-chained verify
short-circuits before its later steps run. That is not a failed check —
it is the clean outcome. Read the printed counts, not the absence of
lines after them. Confirmed 2026-12-10.
