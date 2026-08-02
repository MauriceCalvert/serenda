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
  rules.md         CP-SAT solver constraint reference (technical doc)
  todo.md          loose work items without a single repro
  completed/       activity log; ONE file per entry (news-fragment layout, log.py)
  findings/        one markdown file per finding: NNNN-slug.md
    archive/       closed findings, moved here by tools/cleanup.py
  tools/           findings_lib.py, todo.py, validate.py, cleanup.py, log.py, wt.py
  archive/         retired conductor/player docs; completed.md (pre-cutover monolith)
                   and completed/ (old log entries), retired by tools/cleanup.py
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
assignee:                      optional
---
```

Body convention: `## Problem`, `## Repro`, `## Coverage`, `## Impact`,
`## Fix sketch`. On close, append `## Resolution` (commit SHA, what
changed) and flip `disposition` to `implemented` in the same commit as
the fix — the commit is the atomic close.

`blocked_by` is the only dependency direction stored; the inverse is
derived. The work queue is **ready = open AND every blocker closed**.

## Lifecycle

```
open --> implemented                     (closed by the fixing commit)
   \--> wontfix | duplicate | superseded (terminal, no code)
```

## Invariants (enforced by `tools/validate.py`; wire it into a pre-commit hook)

- Every `rules:` id exists as a law in `docs/Tier1_Normative/laws.md`.
- Every `blocked_by:` id exists (referential integrity).
- No dependency cycles.
- A finding cannot be `implemented` while any blocker is still open.
- An `implemented` finding must have a `## Resolution` section.
- Filename `NNNN-` prefix must match the front-matter id.
Checked separately, **not yet by `validate.py`** (#0266 carries the wiring):

- Every markdown link to a finding file resolves — `python
  workflow/tools/finding_links.py`. `cleanup.py` archives a closed finding,
  which breaks any doc that linked to its live path; `FindingStore` reads both
  directories, so nothing else notices. Two links stayed dead across two sweeps
  before this check existed. **Run it after every `cleanup.py`.**

The hook is not installed automatically. From the repo root (Git Bash):

```
printf '#!/bin/sh\nexec python "$(git rev-parse --show-toplevel)/workflow/tools/validate.py"\n' > .git/hooks/pre-commit
```

## What stayed from the old workflow

`bob.md` and `chaz.md` are evaluation discipline, not session
orchestration: every substantive change to generated output still ends
with a Bob assessment (perceptual vocabulary only) followed by a Chaz
diagnosis (architectural vocabulary only). See CLAUDE.md.
