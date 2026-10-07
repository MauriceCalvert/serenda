# Sérenda `workflow/` — git-native finding tracking

Adopted 2026-06-10, ported from the Brava compiler's workflow system.
It replaces the two-Claude conductor/player protocol (task.md/result.md
handoff), whose documents are preserved in `archive/`.

## Layout

```
workflow/
  README.md        this file
  bob.md           musical-ear persona (perceptual evaluation)
  chaz.md          architectural-diagnosis persona
  todo.md          loose work items without a single repro
  completed/       activity log; ONE file per entry (news-fragment layout, log.py)
  findings/        one markdown file per finding: NNNN-slug.md
    archive/       closed findings, moved here by tools/cleanup.py
  tools/           findings_lib.py, todo.py, validate.py, cleanup.py, log.py, wt.py
  archive/         retired conductor/player docs; spent session handoffs and the CP-SAT
                   rules.md of the deleted subject solver; completed.md (pre-cutover
                   monolith) and completed/ (old log entries), retired by tools/cleanup.py
```

Root `todo.cmd` prints the queue (`tools/todo.py`) then checks
invariants (`tools/validate.py`).

Root `wt.cmd <topic>` (`tools/wt.py`) creates the per-session EXTERNAL
worktree the git model mandates: branch `s/<topic>` off `master`, checked
out at the repo's sibling `serenda-wt/<topic>`. It refuses a topic that
is not a flat slug, or whose branch/path already exists, before touching
git, so no half-made worktree is left behind. See CLAUDE.md GIT.

`tools/cleanup.py` is the housekeeping pass: it archives activity-log
entries older than the two most-recent dates (`completed/` →
`archive/completed/`) and moves every CLOSED finding (disposition !=
`open`) out of `findings/` into `findings/archive/`, keeping the live
finding dir to open work only.
The move is physical only — `findings_lib.FindingStore` reads both
`findings/` and `findings/archive/`, so `#id` references, id-uniqueness,
and `blocked_by` integrity hold regardless of where a finding lives.
Re-running is a no-op.

## What earns a finding (rulings 2026-08-03 and 2026-09-21)

A finding is **not** the default home for a defect you trip over. The default
is **FIX IT**. The operator's 2026-09-21 ruling: *"fix things before creating
findings. a finding is justified only if it involves design work that
absolutely requires its own session. always ask before creating a finding."*

So the test is one question and it is narrow: *does this need DESIGN WORK
whose answer is not yet known, that cannot be done inside any other session?*
Not "out of scope" — that is the outstanding list. Not "it has a clean repro"
— that is a reason to fix it. Not "it needs the ear" — that is
`assignee: operator` on work that already exists, or a line in the log.

**Ask the operator before creating one, every time**, naming what you would
file and why it can be neither fixed nor carried.

A bug in the work you are already doing gets no file here: it goes on the
session's outstanding list and is fixed at the next clean state, before the
next piece of work starts. And a finding whose premise a later measurement
refutes is closed — `superseded` or `wontfix`, with a `## Resolution` — not
re-framed in place and left open.

The full procedure, and the arithmetic that forced the second ruling (9 → 68
open in eight days with no down day, 2.25 filed per closure), is
`way_of_working.md` § *When you find an issue*.

## Finding file format

YAML front-matter, then a free-markdown body.

```
---
id: 2                          integer, stable reference (#2)
slug: cell-validator-never-rejects   kebab label; matches the filename
severity: medium               high | medium | low
disposition: open              open | implemented | wontfix | duplicate | superseded
scope: subject_generator       package/module the fix lands in
rules: [D010, D013]            law ids from docs/Tier1_Normative/laws.md
blocked_by: []                 finding ids that must close first
assignee:                      optional; `operator` means the NEXT action is his
---
```

Body convention: `## Problem`, `## Repro`, `## Coverage`, `## Impact`,
`## Fix sketch`. On close, append `## Resolution` (commit SHA, what
changed) and flip `disposition` to `implemented` in the same commit as
the fix — the commit is the atomic close.

`blocked_by` is the only dependency direction stored; the inverse is
derived. The work queue is **ready = open AND every blocker closed AND not the
operator's**.

`assignee: operator` marks a finding whose next action only he can take -- a ruling he
owes, or a listen. `todo.py` prints those under **AWAITING OPERATOR**, apart from READY,
because a session cannot pick one up: listing them together told every session to act on
work it could not, and seven were sitting in READY on 2026-09-21. It is not "ear-gated
later" -- almost every fix is that. It is "nothing can start until he answers". Reject
fixtures: `tests/todo_queue_test.py`. A blocked finding stays under BLOCKED whatever its
assignee, so a finding appears in exactly one section.

## Lifecycle

```
open --> implemented                     (closed by the fixing commit)
   \--> wontfix | duplicate | superseded (terminal, no code)
```

## Invariants (enforced by `tools/validate.py`; wire it into a pre-commit hook)

- Every `rules:` id exists as a law in `docs/Tier1_Normative/laws.md`.
- Every `blocked_by:` id exists (referential integrity).
- No dependency cycles (fixtures: `tests/validate_findings_test.py`).
- A finding cannot be `implemented` while any blocker is still open.
- An `implemented` finding must have a `## Resolution` section.
- Filename `NNNN-` prefix must match the front-matter id.
- Every markdown link to a finding file resolves (`tools/finding_links.py`,
  wired in by #0266). `cleanup.py` archives a closed finding, which breaks any
  doc that linked to its live path; `FindingStore` reads both directories, so
  nothing else notices — two links stayed dead across two sweeps before this
  check existed.
- Nothing under the root `output/` is tracked (`tools/tracked_output.py`, 2026-10-07).
  `output/` is gitignored scratch, but `git add -f` walks past the ignore rule: thirteen
  design documents had been force-added there and cited from ~100 places before they
  moved to `docs/Tier3_Design/`.

The hook is not installed automatically. There is **one** pre-commit hook and it is
`workflow/tools/lawcheck/pre-commit.sample`, which lints the staged `.py` files and then
runs this validator as its last step. Install it from anywhere in the repo (PowerShell):

```
Copy-Item workflow\tools\lawcheck\pre-commit.sample (Join-Path (git rev-parse --git-common-dir) 'hooks\pre-commit')
```

This used to give a `printf` one-liner writing a validator-only hook straight to
`.git/hooks/pre-commit`. It was wrong three ways and is replaced rather than kept: `printf`
and the path are POSIX on a Windows project; `.git/hooks` does not exist inside a worktree,
where `.git` is a file; and, worst, it OVERWRITES the lawcheck hook with a validator-only
one, so whoever followed it last silently disabled every law checker. See
`workflow/tools/lawcheck/README.md` for what the hook does and why it reports only the
violations a commit introduces.

## What stayed from the old workflow

`bob.md` and `chaz.md` are evaluation discipline, not session
orchestration: every substantive change to generated output still ends
with a Bob assessment (perceptual vocabulary only) followed by a Chaz
diagnosis (architectural vocabulary only). See CLAUDE.md.
