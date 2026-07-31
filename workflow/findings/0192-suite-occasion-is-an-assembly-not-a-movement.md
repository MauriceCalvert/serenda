---
id: 0192
slug: suite-occasion-is-an-assembly-not-a-movement
severity: medium
disposition: wontfix
scope: src/corpus/tools/canonical
rules: []
blocked_by: []
---

# `occasion='suite'` labels 113 pieces -- a suite is an assembly, not a movement

## Repro

The bach_clean build assigns `occasion='suite'` to ~113 pieces (`tMeta`), the second-largest
occasion class. Verify:

```
PYTHONUTF8=1 python -c "import sqlite3; c=sqlite3.connect('gestures/corpus/bach_clean.db'); \
print(c.execute(\"SELECT COUNT(*) FROM tMeta WHERE type='occasion' AND value='suite'\").fetchone())"
```

## Problem

A *suite* is a multi-movement **assembly** (allemande + courante + sarabande + gigue ...),
not a movement-level occasion the way `gigue` or `sarabande` are. It surfaces as `suite`
because the segment split (`gestures/tools/bach_clean/p3_segment.py`) keeps un-splittable
containers whole (operator ruling 2026-07-22) and the occasion oracle then reads the work
title "Suite" rather than the movement. Consequences:

- these 113 "suite" pieces are exactly the multi-movement containers that also carry
  unreliable bars (finding 0189 / 0155) and dominate the T6 form-type ambiguous tail
  (finding 0191) -- a suite-container cannot be a single form_type;
- occasion is meant to be a per-movement classifying bundle (`axes.md`), so `suite` pollutes
  every downstream layer that treats occasion as a genre (T6 form-type, any per-genre stat).

## Fix

Either (a) split the suite containers into their movements at clean time (needs the
movement-boundary detection that the current split oracle skips for un-splittable
containers), assigning each its own dance occasion; or (b) mark suite containers with a
`container=1` flag and exclude them from per-movement occasion statistics and from T6
form-type, routing them to the verify tail. Option (b) is the cheaper interim and pairs
with the `bar_unreliable` flag already on most of them.

## Partial resolution (2026-07-23)

The MIDI track name carries the movement (`<Allemande>` etc.). `occasion_relabel.py`
(Phase 6) reads it and retags + renames the piece. **51 of 113 'suite' pieces relabelled**
to their dance (allemande 19, gigue 19, sarabande 18, courante 17, minuet 13, bourree 10,
gavotte 6).

The remaining 62 cannot be safely fixed from the MIDI: **33 are genuine whole-suite
containers** (French Suites 4/5/6 = one file, 8000+ notes, 7-8 metre segments) whose MIDIs
carry **no per-movement track name or marker** -- and metre changes are NOT reliable
movement boundaries (a single movement can change metre), so a seam-guess split of an
8000-note file is a correctness risk, not undertaken. **29 are single movements whose MIDI
has no `<movement>` tag** -- the movement is genuinely undetermined, so they honestly stay
`suite`. Disposition stays open for the container-split; the naming half is done.

## Resolution — WONTFIX (operator ruling 2026-07-31)

The corpus this describes no longer exists: `bach_clean.db` was deleted with its build, so the
repro above cannot be run. The defect class is closed **by construction** in the successor rather
than fixed, which is why this is `wontfix` and not `implemented` — no code was written for it.

Two independent structural changes each make `occasion='suite'` unreachable:

- **`suite` is not in the occasion vocabulary at all.** `interpret_occasion._FORMS` is the single
  form-word table, and `suite` is absent from it, so `form_term` cannot return it from a title.
- **A container genre yields no occasion.** `suite` IS in `interpret_occasion._CONTAINERS`, and
  `occasion()` returns `None` for a container genre rather than reading it as the movement's form
  — the finding's option (b), taken as the default. Those movements carry `tMovementClass.occasion
  IS NULL` and land in the verify tail, counted in invariant 14's report ("N movements with no
  stated occasion") rather than polluting a per-genre statistic.

The container-split half (option (a)) also stopped being this finding's problem. Under the entity
model a movement belongs to its FILE (E2) and `tMovement.ordinal` is its position in the WORK
(E18), so a multi-movement file is a modelled fact with a named boundary authority, not an
un-splittable blob wearing one occasion. A file the loader cannot resolve is refused into
`tFileReject` with a stated reason (invariant 9), never stored under a guess.

What is NOT claimed: that every such movement now gets its right dance. It does not — it gets
`None`, honestly, which is the whole of what this finding asked for on the statistics side.
