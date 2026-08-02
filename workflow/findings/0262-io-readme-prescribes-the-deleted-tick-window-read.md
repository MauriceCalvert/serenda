---
id: 0262
slug: io-readme-prescribes-the-deleted-tick-window-read
severity: medium
disposition: implemented
scope: src/analysis/io, src/analysis/device, src/analysis/proof, src/analysis/contract, src/analysis/decoration, src/analysis/interpret
rules: [E002, E007]
blocked_by: []
---

# `src/analysis/io/_readme.md` documents the canonical read edge as the DELETED `tTrack` tick-window join, so the harness's own read contract prescribes SQL that cannot execute — the exact mistake that has already taken the device leg down once

## Problem

`src/analysis/io/_readme.md:3-4` declares its folder *"the only place analysis code touches a
corpus DB"*. Its description of how that touch works is wrong, and wrong in the specific way
that has already caused an outage.

## Root cause

`src/analysis/io/_readme.md:8-10`:

```
- `canonical_reader.py` — the same job against the canonical Bach corpus, whose unit is the
  **movement** and whose notes come from `tNote JOIN tTrack` inside the encoding's half-open
  tick window, ordered by `onset_tick`.
```

`canonical.db` has **no `tTrack` table** (`sqlite_master` holds `tActuator`) and `tMovement` has
no `tick_lo`/`tick_hi`. The module described says the opposite four lines from the code —
`src/analysis/io/canonical_reader.py:14-16`:

```
  * note membership is the FOREIGN KEY `tNote.actuator -> tActuator.movement` (E3).
    The half-open tick window is gone: it was a range predicate standing in for a key,
    and every consumer reimplemented it;
```

and the query it actually issues, `canonical_reader.py:67-72`:

```sql
SELECT n.onset_tick, n.Duration, n.actuator, n.midiNote
...
JOIN tActuator a ON a.ID = n.actuator
```

The readme also contradicts CLAUDE.md's capitalised *"The half-open tick-window read is GONE."*

## Why this is not cosmetic

The mistake the readme prescribes has already happened, and the record is in the tree —
`src/analysis/device/deco_context.py:17-19`:

```python
# Through the DISPATCH, not the legacy reader. This module called `load_piece` directly, whose SQL
# joins `tTrack.piece` -- a column `canonical.db` does not have -- so the WHOLE device leg crashed
# on the live Bach corpus.
```

A reader who follows the folder's own contract writes exactly that bug. **17 files reach this
read edge** (11 under `src/analysis/`, plus `src/analysis/run.py`, 4 test modules and
`tools/analysis/analysis_engine.py`), and there is no second path.

## Blast radius — the wider readme drift

Measured over the 11 `_readme.md` files under `src/analysis/`:

- **11 bullet-claimed-but-absent module names** across 5 files (`io/_readme.md:21`,
  `contract/_readme.md:10`, `proof/_readme.md:7,8`, `device/_readme.md:9,19,26,34,38`);
- **13 present-but-undocumented modules**;
- **2 packages with no `_readme.md` at all** — `src/analysis/decoration/` and
  `src/analysis/interpret/` — against commit `777985fe`'s own stated invariant, *"a `_readme.md`
  in every folder under src/"*. Both are live: CLAUDE.md states phases 8 (decorate) and 9
  (interpret) are in the canonical chain and gated by `canonical_certify`.

Separately, **34 lines across 22 tracked files cite a deleted dossier** (`data/` 5,
`docs/Tier3_Design/` 9, and the rest across `src/`). These are references to analysis artefacts
removed with the corpus rebuild; each is a claim whose evidence no longer exists in the tree.

## Fix sketch

1. Rewrite `io/_readme.md:8-10` to describe the actuator foreign-key read (E3), and sweep the
   other 10 `_readme.md` files against their packages: delete phantom bullets, document the 13
   undocumented modules, and write the two missing files.
2. The deleted-dossier citations need a decision, not a sweep: each is either restated as an
   **authored** assertion or re-derived against `canonical.db`. See the plan's stage on the
   phase-bank prelude constants — that is the load-bearing instance.

## Reject fixture (E007)

A checker that parses each `_readme.md` bullet naming a `*.py` and asserts the file exists in
that package, and conversely that every module in the package is named by some bullet.

**Must reject today:** `io/_readme.md:21`, `contract/_readme.md:10`, `proof/_readme.md:7,8`,
`device/_readme.md:9,19,26,34,38` — 11 phantom names; and the two packages with no `_readme.md`.
**Must not reject:** a package whose readme groups modules under a prose heading rather than
one-bullet-per-file, so the checker cannot degenerate into a formatting rule.

For the tick-window sentence specifically, the falsifiable form is a grep-level guard: no file
under `src/analysis/` may name `tTrack` or `tick_lo` in a canonical-read context. It rejects
`io/_readme.md:8-10` today and stays silent on `corpus_reader.py`, which reads the LEGACY schema
where `tTrack` is real — that second direction is what stops the guard from being a blanket ban.

## Refuted while filing — three claims that circulated and are WRONG

Recorded so they are not repeated:

1. **`docs/Tier3_Design/analysis_harness.md` §15 does NOT call #0227/#0228 "two open findings".**
   `grep -n "0227\|0228"` on that file returns nothing. §15 cites #0252/#0253/#0254, all correct
   and all genuinely open. (§15 did say it before commit `58beda9a`; that commit fixed it.)
2. **`.claude/skills/banalyser/SKILL.md` does NOT list #0227/#0228 as open blockers.** Lines
   109-112 read: *"#0227 … and #0228 … are both **implemented** and no longer block a run."*
3. **SKILL.md's coverage figures are correct.** It says 192 (not the 189 that circulated), and
   192 is right: `vMovement` 1,322, genre non-empty 192, work_genre non-empty 1,166. Both SKILL.md
   and `analysis_harness.md` correctly label 523 as **projected at the next rebuild**, keeping
   the catalogue truth and the built-corpus truth apart.

`workflow/runbook.md`'s single analysis statement is also clean.

## Resolution

Implemented, with the checker the finding asks for
(`tests/analysis/readme_drift_test.py`, four checks, proven to reject).

**The tick-window sentence is rewritten.** `io/_readme.md` now describes the actuator foreign
key (E3) and says the half-open window is gone. The grep-level guard refuses `tick_lo`/
`tick_hi` anywhere under `src/analysis/`, and refuses `tTrack` beside `canonical` **in
documentation only** -- the second direction the finding asks for, and it is why: in a `.py`
that pairing is how the tree RECORDS the outage (`device/deco_context.py` says the module
"joins `tTrack.piece` … so the WHOLE device leg crashed"), and a guard that deleted that
sentence would delete the only account of what the readme cost. A README saying it is
PRESCRIBING it.

**The wider drift is swept.** Measured by the checker rather than by hand: 13 phantom module
names across 5 readmes (all files that moved to `tools/` under A010, plus `provenance.py` →
`corpus_provenance.py` and the deleted `worksets.py`) and 12 undocumented modules. Both are
now zero, and both directions are gated -- "no phantom bullets" alone is satisfied by a readme
with no bullets, and "every module documented" by one that lists everything and describes
nothing. The checker deliberately does NOT impose one-bullet-per-file, so a readme may group
modules under a prose heading.

**The two missing `_readme.md` files are moot:** `src/analysis/decoration/` and
`src/analysis/interpret/` have both been DELETED -- the decorate and interpret passes live in
`src/corpus/tools/canonical/` and run inside `build_canonical.cmd`. The remedy is to record
that their subject is gone, not to write two files about nothing; `check_every_analysis_package_has_a_readme`
keeps the invariant true for the packages that do exist.

**Not done:** the 34 deleted-dossier citations across 22 tracked files. The finding says
correctly that they need a decision per citation and not a sweep -- each is either restated as
an AUTHORED assertion or re-derived against `canonical.db`. The dossier CONVENTION that would
let them be re-derived is now written down (`analysis_harness.md` §15a), which is the
precondition; the citations themselves are filed as **#0269**.
