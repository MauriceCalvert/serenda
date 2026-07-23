---
id: 0189
slug: per-change-timesignature-schema
severity: medium
disposition: open
scope: gestures/tools/bach_clean
rules: [E007]
blocked_by: []
---

# `tTimeSignature` cannot express metre changes — 113 bach_clean pieces carry unreliable bars

## Repro

`bach_clean.db`'s `tTimeSignature` stores **exactly one row per piece** (882 rows / 882
pieces; columns `piece, numerator, denominator` — no onset). Internal metre changes are
therefore unrepresentable. The Phase-6 rebar (`gestures/tools/bach_clean/rebar.py`,
finding #0155) recomputes `bar = floor(Offset / bar_len) + 1` for constant-metre pieces
and, because a single `bar_len` cannot describe a metre-changing score, **flags 113
pieces (12.8 %)** it cannot rebar correctly:

- **51 `degenerate_meter`** — a `1/X` signature (1/8, 1/16, 1/4): the metre itself was
  mis-derived, so `bar` and `beat_strength` off it are meaningless throughout (e.g.
  BWV0809 Suite: stored 1/8 → 1247 bars for 155.8 whole notes).
- **62 `meter_change`** — >1 % of notes disagree with the single-metre recompute: the
  piece changes metre mid-way (recitatives, Goldberg variations, whole suites/sonatas
  concatenated on one offset axis).

Verify:
```
PYTHONUTF8=1 python -c "import sqlite3; c=sqlite3.connect('gestures/corpus/bach_clean.db'); \
print(dict(c.execute(\"SELECT value,COUNT(*) FROM tMeta WHERE type='bar_unreliable' GROUP BY value\")))"
```

## Impact

The 113 flagged pieces (200,298 notes = 19.3 % of the corpus) have correct pitch /
offset / duration / voice data, so harmony/NCT/interval/gesture analysis works; but their
`bar`-derived layers (`tNoteDeco.beat_strength`/`on_beat`, `tKeyArea` windowing,
`tHarmony`/`tNoteRole` area attribution, `tCadence`/`tSection` bar numbers) are
unreliable. They are kept and flagged, not deleted (operator ruling 2026-07-23) —
bar-dependent analysis excludes them via `tMeta 'bar_unreliable'`.

## Fix (the real source repair)

Make the metre model per-change: `tTimeSignature(piece, numerator, denominator, onset)`
with one row per metre change, populated in the upstream extractor (external barok/music21
pipeline that authors `bach.db`) or at clean time from the movement seams. Then the rebar
can compute `bar` per metre segment and the flag set shrinks to the genuinely free-metre
pieces (recitatives). Until then `bar` is authoritative only on the ~769 rebarred pieces.

## Related follow-up

Audit the T1/T2/T3/T4 decoration+interpret consumers of `tNote.bar` to **respect the
`bar_unreliable` flag** (skip or down-weight flagged pieces) — currently they read `bar`
unconditionally. See memory `tnote-bar-reliability-profile`, finding
`workflow/findings/archive/0155-corpus-tnote-bar-unreliable.md`.
