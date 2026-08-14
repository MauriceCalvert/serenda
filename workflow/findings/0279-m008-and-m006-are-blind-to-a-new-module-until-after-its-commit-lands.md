---
id: 0279
slug: m008-and-m006-are-blind-to-a-new-module-until-after-its-commit-lands
severity: high
disposition: implemented
scope: workflow/tools/lawcheck/gitdate.py, workflow/tools/lawcheck/check_m008.py, workflow/tools/lawcheck/check_m006.py
rules: [M008, M006, E007]
blocked_by: []
---

# M008 and M006 are blind to a new module until after the commit that introduces it lands

## Repro

Write a new module of more than 80 statements anywhere under a governed path, do not commit it,
and lint it:

```
.venv\Scripts\python.exe workflow\tools\lawcheck\lawcheck_run.py <new_module>.py
```

Exit code 0, no output. The cap is not enforced.

Measured 2026-08-06 while transcribing step 1 of `docs/Tier4_Specs/planner_authority_specs.md`:
`workflow/tools/lawcheck/r1_rules.py` was written at **98 statements against a cap of 80** and
`lawcheck_run.py` exited 0 on it, both bare and under `--new-only`. The oversize was found only
because the spec was revised to state MEASURED statement counts and the transcriber ran
`check_m008._statement_lines` by hand.

## Root cause

`check_m008.check` gates on `gitdate.is_new(path=path)`, and `gitdate.add_date` resolves a file's
add-date with `git log --diff-filter=A`, which sees only **commits**. An untracked or merely
staged file has no add-date, so `is_new` returns False and the file is treated as grandfathered.
That is deliberate and documented in `gitdate.py`'s own docstring — *"the path is untracked ...
treated as EXEMPT -- we never fail closed on a file whose provenance we cannot establish"*.

The fail-open is right for a file whose provenance is genuinely unknown (a vendored drop, a
checkout at a shallow depth) and wrong for a file that is new **because it does not exist at
`HEAD`** — a state `git status` can tell apart and `add_date` cannot. The two cases are currently
conflated, and the size cap is therefore not enforced at the one moment it would help: while the
module is being written.

`check_m006.check_paths` gates on the same `gitdate.is_new`, so the duplicate-basename scan has
the identical hole: a new file colliding with an existing basename is invisible until after it
lands.

## Why this is its own session

It is a defect in the lawcheck suite reachable by every future new module, not a defect in L028 —
L028's own four modules are all under cap (73 / 31 / 68 / 38, measured). Repairing it means
deciding how `is_new` should read the **index** rather than the log, and how to keep the
genuine-unknown fail-open while closing the not-at-HEAD case. That is a design question about
`gitdate`'s contract, and nothing to do with the law being transcribed.

## Workaround in place

Step 1 states MEASURED statement counts in the spec (`planner_authority_specs.md` §3.3a) and
§15 requires `check_m008._statement_lines` to be run by hand over each new module before the
gate. That is a procedure, not a fix: it works only where someone wrote the numbers down.

## Suggested direction (not a decision)

`is_new` could treat "absent from `HEAD` but present on disk" as NEW, via
`git ls-tree HEAD -- <path>` returning empty, and keep the current fail-open only for the case
where `HEAD` itself cannot be resolved. That distinction is testable and would close both M008
and M006 without weakening the vendored/shallow-checkout behaviour the docstring defends.

## Resolution

Implemented the suggested direction, entirely in `gitdate.py` — no change to `check_m008.py`
or `check_m006.py`, which already delegate the not-retroactive gate to `gitdate.is_new` (A007).

`gitdate.is_new` now splits the no-add-date case instead of blanket-grandfathering it. The
`SERENDA_LAWCHECK_NEW` test seam still wins first, and a committed add-date still grandfathers
strictly by date; only when `add_date` returns None does the ambiguity resolve, via a new
`_absent_from_head(*, path)` probe:

- `git -C <dir> rev-parse --verify -q HEAD` resolves, the path exists on disk, and
  `git -C <dir> ls-tree HEAD -- <path>` is empty → the file is a brand-new module absent at
  HEAD → **NEW**.
- HEAD unresolvable (git absent / no commit yet), path not on disk, or path present in HEAD's
  tree with no add-date (shallow/vendored) → the fail-open survives → **not new**.

The probe anchors git at the file's own directory and passes the resolved absolute path,
matching `add_date`'s idiom, so the verdict is independent of cwd or path spelling. The module
docstring and `add_date`'s contract note were rewritten in the same edit: the fail-open is now
scoped to genuinely-unknown provenance only, and a None from `add_date` is documented as a raw
"no committed add-date" fact that `is_new` — not `add_date` — disambiguates.

Falsifiable fixtures added to `workflow/tools/lawcheck/lawcheck_test.py`:

- `check_is_new_true_for_uncommitted_new_file` — a written-but-unadded oversize module: asserts
  `is_new` True AND `check_m008.check` returns `["M008"]` (both were silent before the fix).
- `check_is_new_true_for_staged_but_uncommitted_file` — the staged-not-committed variant; still
  NEW, because `ls-tree` reads HEAD, not the index.
- `check_m006_flags_uncommitted_duplicate_basenames` — two untracked files sharing a basename;
  `check_paths` flags both (invisible before the fix).
- `check_is_new_false_when_head_unresolvable` — an initialised repo with no commit; asserts
  `is_new` False. This is the falsifier that stops the fix becoming fail-CLOSED: remove the
  HEAD-resolves guard and it turns red.

`laws.md` needs **no change**: M008 and M006 already state they are "grandfathered by date", and
the untracked/uncommitted fail-open was never a documented guarantee — it was an implementation
accident of reading `git log` alone. Only `gitdate.py`'s own docstring asserted the old
behaviour, and it is corrected here.

Interplay: this unblocks **#0281** (M009), which was waiting on `is_new` seeing uncommitted
modules. It does **not** touch **#0250** (an oversize `domain_plan` module), which is a separate,
already-committed breach and must be fixed at its own source.
