---
id: 0269
slug: thirty-four-lines-cite-a-deleted-dossier
severity: low
disposition: open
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
