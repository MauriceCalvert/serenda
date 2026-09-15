---
id: 395
slug: exordium-octave-dodge-prices-a-line-off-the-midi-range
severity: high
disposition: open
scope: exordium.exordium_safe_octave
rules: [L003, D003]
blocked_by: []
---

## Problem

`duetto` in G at seed 1005 does not compose. The exordium's collision dodge crashes while it prices a
candidate opening octave whose line leaves MIDI:

```
seed 1005: FAILED: MIDI out of range: line at opening=(6, oct 7), key=G leaves valid MIDI [0, 127]
```

The call path is `driver.compose` -> `_render_body_stages` -> `imitative.render_model_body` ->
`exordium_span.render_exordium` -> `exordium_span_octave.dodge_octave` ->
`exordium_safe_octave._find_safe_octave` -> `_score_octave_penalty` ->
`theory.harmony_scale.degrees_to_midi_with_octave` (the assert).

Suspected root, from the code (not yet traced for this seed):

- `_find_safe_octave` walks the candidates `default_octave + d * k` (k in 0..3, d in 0, +1, -1),
  clamped only to octaves 1..7, and stops early only at a zero penalty.
- It prices each candidate with `_score_octave_penalty`, which converts through the STRICT
  `degrees_to_midi_with_octave`. A candidate whose line leaves MIDI [0, 127] is therefore a crash,
  not a skipped candidate.
- The screening variant exists for exactly this probe: `degrees_to_midi_or_none`'s docstring says
  an octave-fitting probe "skips a None line rather than crashing", and `_octaves_in_band` already
  uses it. But that filter runs only when `band_is_hard` (a consort line). A keyboard voice
  (duetto: harpsichord) has no allowed set, so every octave up to 7 is priced.
- The search reaches a far octave only when every nearer candidate priced above zero, so a
  collision or crossing at each nearer seat is part of this. Why this entry collides at every nearer
  seat at G/1005 is not traced.

The failed seed writes no `.brief` and no `.trace` (only `batch_summary.txt`), so the drawn subject
is not recorded. That is the same debuggability gap #0377 records (D003).

## Repro

Verified 2026-09-15 on master `33f7155e`. The same message was seen on `5bf772b7`.

```
$env:OPENBLAS_NUM_THREADS=1; $env:OMP_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
```

Exit 1, with the message above.

## Fix sketch

- First trace the seed: which entry, which default octave, and what each nearer candidate costs.
  If every nearer seat collides, the defect may be the entry's register seat, not the search.
- A line that leaves MIDI is never a candidate: screen it out (L003: the physical bound excludes,
  it is not priced), the way `_octaves_in_band` screens a consort line. Screening alone must not
  become a fallback that picks a far octave. If no in-range candidate exists, the refusal names the
  entry and the seat.
- Must-reject fixture: a line whose far octaves leave MIDI, with collisions at every nearer octave.
  The search must return an in-range octave or refuse with a message, never crash in the pricing.

## Why its own session

The seat search is shared by every imitative genre's exordium. Changing which octaves it prices
changes the chosen octave whenever the search reaches its far candidates, so it changes notes. That
needs a prediction, a confirming compose, and the Bob -> Chaz pass. #0377 (duetto C/1000, the
episode's free tail) is a different root.
