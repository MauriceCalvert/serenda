---
id: 0228
slug: gesture-phase-ignores-the-slice-and-mines-the-whole-corpus
severity: high
disposition: open
scope: src/analysis/gesture/gesture_mine.py, src/analysis/gesture/gesture_regions.py, tools/analysis/analysis_engine.py
rules: [A007]
blocked_by: []
---

# Phase 7 reports a whole-corpus gesture grammar as if it were the slice's

## Repro

```bash
tools\analyse.cmd --catalog BWV --numbers 846,847
```

```
phase 2 selection      0.0s  {'movements': 4, ...}
phase 7 gesture        3.6s  {'vectors': 247, 'dimensions': 29, 'scaled': 247,
                              'grammar_pieces': 247, 'grammar_summary': ...}
```

Four movements were selected. Phase 7 mined 247 pieces and wrote them into the slice's
own run directory as `gesture_grammar.yaml`.

## Root cause: the slice reaches the phase as a LABEL, never as a filter

`phase_7_gesture` calls two functions that take a corpus, not a piece list:

```python
region  = load_region(ctx.db_path)                       # gesture_regions.py:141
grammar = mine_composer(ctx.db_path, ctx.slice.name)     # gesture_mine.py:47
```

`load_region(db_path)` and `mine_composer(db_path, composer)` both open the DB and iterate
`piece_tonics(conn)` — *every* piece in it. The second parameter of `mine_composer` is
named `composer` and is a naming label for the emitted grammar; the engine passes
`ctx.slice.name` into it, so the slice's name appears on whole-corpus data. Every other
phase (3, 4, 5, 6, 8) reads `ctx.movements` and honours the selection.

The mislabelling is the damaging part. The output lands in
`<run dir>/gesture_grammar.yaml` beside `piece/`, `form/` and `features.json`, which *are*
the slice's — so a later reader, human or agent, has no way to tell that one file in the
directory answers a different question.

## Why it matters now

The gesture leg is the vocabulary half of a genre analysis (banalyser's honesty gradient
calls vocabulary the one genuinely extractable tier). Under genre addressing —
`--genre allemande` — a caller is asking precisely "what is the gesture vocabulary of the
allemandes", and phase 7 currently answers "what is the gesture vocabulary of Bach", with
the allemande's name on it.

## Fix

Thread the selection: give `load_region` and `mine_composer` an explicit movement-id
argument (the engine already has `ctx.movements`), and keep the label parameter separate
from the filter so the two can never be confused again. A slice of zero eligible
two-voice movements is a legal state to REPORT, as phase 7's docstring already says — but
it must be the slice's zero, not the corpus's 247.

## Reject fixtures (E007)

A two-movement slice over a many-movement corpus must mine exactly those two: a fixture
whose corpus is strictly larger than its slice, asserting the mined piece count equals the
slice size, fails today and passes after.
