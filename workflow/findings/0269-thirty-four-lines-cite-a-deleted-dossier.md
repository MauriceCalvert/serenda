---
id: 0269
slug: thirty-four-lines-cite-a-deleted-dossier
severity: low
disposition: implemented
scope: docs/Tier3_Design, data, src
rules: [E002]
blocked_by: []
---

# 34 lines across 22 tracked files cite an analysis dossier that was deleted with the corpus rebuild — each is a claim whose evidence no longer exists in the tree

## Problem

[#0262](0262-io-readme-prescribes-the-deleted-tick-window-read.md) measured them and closed on
its other half. These are the remainder: references to `docs/Tier3_Design/<name>_analysis/`
folders that were removed because every number in them addressed the retired `bach.db`.
Measured 2026-08-02: **34 lines, 22 tracked files** — `data/` 5, `docs/Tier3_Design/` 9, the
rest across `src/`.

A citation whose source is gone is not a broken link. It is a **number in the code or the docs
with nothing behind it**, and the reader cannot tell which of the two states it is in: an
assertion someone measured and could measure again, or an artefact of a corpus generation that
no longer exists.

## Root cause

The dossiers were deleted (correctly — their movement ids addressed an id space `canonical.db`
does not share) and the citations were not swept with them. Nothing gated the sweep because
there was no convention for what a committed dossier IS.

## Why this is not a sweep

#0262 says it, and it is right: *"the deleted-dossier citations need a decision, not a sweep:
each is either restated as an **authored** assertion or re-derived against `canonical.db`."*
A find-and-replace would either delete a real constant's only justification or leave a dead
pointer wearing a new path. The load-bearing instance #0262 names is the phase-bank prelude
constants — numbers the composer runs on, whose provenance is a folder that is gone.

## What has changed since it was filed

The precondition is now in place: the **committed-dossier convention** is written down
(`analysis_harness.md` §15a) — `docs/Tier3_Design/<slice>_analysis/` holding the dossier, the
`result.json`, the `args.json` AND a `corpus_stamp.json`, without which a later reader cannot
tell which corpus generation a claim describes. A re-derived citation now has somewhere to
point that will not decay the same way, and `run.json` (#0260) is where the stamp is copied
from.

## Fix sketch

Per citation, and in this order:

1. is the number still LOAD-BEARING? Several are prose about a superseded design and want
   deleting, not re-deriving.
2. if it is, can it be re-derived against `canonical.db`? Then re-derive it, commit the dossier
   under §15a with its stamp, and repoint the citation.
3. if it cannot — the measurement needed a corpus generation that is gone — restate it as an
   AUTHORED assertion, with the date and the corpus it came from, so a reader knows it is a
   choice and not a measurement.

## Reject fixture (E007)

A checker in the shape of `tests/analysis/readme_drift_test.py`: every `<name>_analysis/` path
cited under `docs/`, `data/` or `src/` must name a directory that exists. **Must reject** the
34 lines as they stand; **must not reject** a citation of a dossier that exists AND carries a
`corpus_stamp.json`, so the checker cannot be satisfied by recreating an empty folder.

## Severity

Low: nothing is wrong at runtime, and the numbers that matter are pinned in code with tests
around them. It is a documentation-integrity defect, and it is filed rather than fixed here
because the decision is per citation and some of them are the operator's.

## Resolution

Implemented 2026-08-25 (findings-drain pass). Count reconciled first: the finding's "34 lines /
22 files" was measured on the branch it was authored on; on current master (`605796c5`) the
actual inventory is **20 citation lines across 15 files, all pointing at 5 deleted dossier
directories** (`wtc_prelude_analysis` 8, `pedal_analysis` 4 incl. `recipe_driven_realizer.md`,
`telemann_fantaisie_analysis` 5, `bwv1054_analysis` 2, `rameau_clavecin_analysis` 1). All five
directories are gone.

**Per-citation disposition: all 20 RESTATED AS AUTHORED**, none deleted, none re-derived.

- Re-derivation (step 2) needs a `canonical.db` read, and the corpus DBs are main-checkout only
  (absent in the worktree), so step 3 governs every line: restate as an authored assertion with
  its corpus provenance so a reader knows it is a choice-from-a-now-gone-measurement, not a live
  measurement.
- None was pure superseded-design prose that step 1 would delete: every one justifies a **live**
  construct — the `prelude_arch` geometry (`constants_figuration`, `domain_plan_figuration`,
  `progression_planner`, `spun_cell`, `spun_gesture`, `skeleton`, `prelude_arch`), the pedal
  root-statement numbers 99% / 21% (`realize_broken_chord`, `chord_ladder_pos`,
  `recipe_driven_realizer`), or a live genre doc's archived-annex pointer (the telemann / bwv1054
  / rameau design docs). So each claim stands; only the dead `<name>_analysis` pointer was
  removed, replaced by "authored ... source dossier retired in the canonical.db rebuild (#0269)".
- Each restatement DROPS the `<name>_analysis` token entirely (verified by a full-tree sweep:
  zero `<name>_analysis/` directory citations remain, and the only surviving `_analysis` tokens
  are `bwv855_analysis.md` / `bwv0772_analysis.md`, which are real FILES, not deleted dossier
  directories).

**Checker (E007 reject fixture):** `tests/analysis/dossier_citation_test.py`, in the shape of
`readme_drift_test.py`. `dead_dossier_citations` finds every `<name>_analysis/` directory
citation under `docs/`/`data/`/`src/` and flags any whose directory does not exist **or lacks
its `provenance.json` stamp** (S15a). Four tests, all green: the real-tree scan (empty after
this fix); **must-reject** a citation of a missing dossier; **must-reject** an existing dossier
*without* its stamp (so an empty folder cannot satisfy it — the clause the finding names); and
**must-not-reject** a stamped dossier that exists. The `<name>_analysis.md` file form is out of
scope by design (it is a file, not a dossier directory).
