---
id: 0228
slug: gesture-phase-ignores-the-slice-and-mines-the-whole-corpus
severity: high
disposition: implemented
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

## Resolution (2026-07-31)

The selection is threaded, and the label is kept separate from the filter so the two can
never be confused again -- `mine_composer(db_path, composer, *, movements=None)`, where
`composer` NAMES the emitted grammar and `movements` FILTERS what is mined. `load_region`,
`piece_tonics`, `piece_notes` and `_detected` all take the same keyword.

The restriction goes into the SQL, not into a post-fetch filter: the whole-corpus note read
is 3.5M rows, which is the wrong thing to pull across for a four-movement slice. One shared
`restrict()` helper appends `AND <column> IN (...)` to each query. The ids are interpolated
rather than bound because a slice can exceed SQLite's variable limit, and `int()` is the
guard that makes that safe -- there is no string to inject, and `column` is a literal fixed
in the module.

`None` means the whole corpus (a REAL caller -- the ruler compares two composers' entire
regions), and an empty tuple is refused outright, because an empty restriction would mine
nothing and report success: the exact failure this finding is about, inverted.

`mine_composer`'s `assert pieces >= 1` is RELAXED for a slice, not removed. A whole-corpus
mine that reduces nothing is a broken corpus and stays loud; a narrow slice holding no clean
two-voice movement is a legal, reportable zero -- which is what phase 7's docstring already
claimed and could not previously deliver.

Confirmed on the finding's sibling repro (`--genre allemande`, 17 barrable movements):

```
phase 7 gesture  {'vectors': 7, 'dimensions': 29, 'scaled': 7,
                  'grammar_pieces': 7, 'mined_from': 17}
```

7 clean two-voice movements out of the slice's 17 -- not the corpus's 247. Phase 7 also now
reports `mined_from`, so the run record states what the grammar was mined from rather than
leaving it to be inferred from a filename.

### Falsifiability (E007)

`tests/analysis/gesture_slice_test.py`, 10 checks. Every one builds a corpus STRICTLY
LARGER than the slice it asks for -- the shape this finding names -- so on the old code the
mined count equalled the corpus and each fails. `check_the_corpus_is_strictly_larger_than_
the_slice` asserts that premise directly, because a fixture whose corpus equals its slice
would pass against the unfiltered code and prove nothing. Both directions are covered: the
whole-corpus assert must still fire on a corpus in which nothing reduces, and `restrict`
must refuse an empty movement set.
