---
id: 483
slug: six-bach-finals-entries-were-extracted-at-one-bar-length-from-metre-changing-movements
severity: medium
disposition: open
scope: tools/extract_bach_finals.py, data/cadences/bach_finals.json
rules: [L017]
blocked_by: []
---

# Six bach_finals entries were extracted at one bar length from metre-changing movements

## Problem

`tools/extract_bach_finals.py::_final_gesture` reads a final's closing window, its verticals and its body
currency at ONE bar length, taken from `tMovement.time_num` / `time_den`. A movement that changes metre
mid-piece carries a `tMovementMetre` relation instead, and 51 of the corpus's 1272 metred preferred
movements do (`data/mined/nvoice/populations/populations.yaml`, `bar_clock.metre_changes`). For those, a
single bar length puts notes in the wrong bar, so the extracted window may not be the final's own bars.

Six committed entries of `data/cadences/bach_finals.json` resolve to such movements: **BWV 212.4, 212.6,
212.20, 245.24, 599.1 and 649.1**.

BWV 212.4 matters beyond bookkeeping: it is the ONLY 3-voice major final the draw offers in 3/4
(`data/mined/nvoice/finals_census/`), and the close-playability ruling of 2026-09-17 reads its seating.

## Repro

Read-only, master `7f1345eb`:

```
.venv\Scripts\python.exe -c "import json;
rows=json.load(open('data/cadences/bach_finals.json'));
print([r['bwv'] for r in rows][:3])"
```

then join each entry's `movement_id` against `tMovementMetre` in `corpus/canonical.db` (the audit is staged
at `data/mined/nvoice/finals_census/finals_census.yaml`, key `bar_arithmetic_audit`: 13 of 162 candidate
movements change metre; 6 resolve to committed entries; 2 carry a staged row).

## Coverage

The N-voice prelude S0 finals census re-runs the same reading, so its IDENTITY check cannot catch this: a
wrong bar length is wrong identically on both sides. The defect is in the vocabulary, not in the census.

## Impact

- Six finals may carry a window, verticals or currency that are not the music's.
- A draw that selects one of them seats a close built from the wrong bars; 212.4 is the sole 3/4 3-voice
  major candidate, so a 3/4 keyboard prelude at three voices would always draw it (the reason R10 was
  ruled to {4/4} on 2026-09-17).
- Re-extraction is not free: it re-keys the library against the current corpus generation, re-derives
  `body_currency`, and changes which metres `final_coverage.final_drawable` offers, so it moves every
  running genre's close. That is why this is its own session, ear-gated, and not a fix on the spot.

## Fix sketch

Read the bar clock from the metre RELATION, never from the movement's single signature: one definition,
shared with whatever else bars a movement (L017; `analysis.io.canonical_grid` already derives the grid,
and `tools/nvoice_corpus.py::bar_clock_faults` asserts note-by-note agreement). Then re-extract the
library on the current corpus generation, and hear a close set before and after, since every running
genre's final comes through this vocabulary.
