---
id: 525
slug: six-bach-finals-entries-were-extracted-at-one-bar-length-from-metre-changing-movements
severity: medium
disposition: implemented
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

## Operator ruling 2026-09-21

**CHECK THE SIX AND DROP ANY THAT ARE WRONG. Do not re-cut the library here.**

Six stored endings were cut using a single bar length from pieces that CHANGE METRE partway
through, so they may not be the real closing bars. Verify those six against the corpus; drop the
ones that are wrong. Cheap, bounded, and only pieces that actually drew a bad ending change.

Losing BWV 212.4 removes the only three-voice 3/4 major close. Accepted: nothing live needs it
today, and a wrong ending is worse than a missing one.

The FULL re-cut is not refused -- it is SCHEDULED ELSEWHERE. It rides with the corpus freeze
rebuild (#0405 / #0475, ruled the same day), so its ear cost is paid once rather than twice. Do not
start it here.

Method note: a movement that changes metre has no single bar length. It must be refused by name and
counted out of the population, never averaged.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Resolution (2026-09-21) -- two of the six were wrong, and both are now refused by name

Fixed in one change with #0425, because both findings act on the same cut. Branch
`s/f0425-finals`, against the rebuilt and certified `canonical.db`.

**The bar clock is the movement's own, read once.** `tools/bach_finals_window.closing_window`
takes an `analysis.io.canonical_grid.MovementGrid` -- `tMovement.origin_tick` plus the metre
RELATION -- and derives the window from it. That is the single definition the fix sketch asked for
(L017), and it is the only reader that already treats a numerator-1 signature as an anacrusis
marker rather than a metre. `tools/extract_bach_finals.py` no longer reads `tMovement.time_num` /
`time_den` at all: the `metre` an entry carries is the **WINDOW's**.

**The six, checked. Two were wrong; four were cut at the right bar length after all.**

| entry | head signature | metre at the close | verdict |
|---|---|---|---|
| BWV 212.4 (mvt 304) | 3/4 | **4/4** | WRONG -- refused by name |
| BWV 212.6 (mvt 306) | 3/4 | **4/4** | WRONG -- refused by name |
| BWV 212.20 (mvt 320) | 3/8 | 3/8 | right; kept |
| BWV 245.24 (mvt 803) | 3/8 | 3/8 | right; kept |
| BWV 599.1 (mvt 701) | 4/4 | 4/4 | right; kept |
| BWV 649.1 (mvt 61) | 4/4 | 4/4 | right; kept |

212.4 and 212.6 are exactly the defect the finding named: a 1.5-whole-note "two-bar" window built
at a 3/4 bar length from a close whose bars are 4/4, then stored and offered as a 3/4 gesture.
They are refused, not repaired, because their windows STRADDLE the change -- the last bar is 4/4
and the one before it 3/4, so no single bar length governs the window. That is the ruling's method
note in code: `closing_window` returns None, and `extract` prints the refusal list.

**Refused by name, 7 movements of 1102 candidates:** BWV 1051 (mvt 198), BWV 1067 (716),
BWV 202 (257), BWV 212 (304), BWV 212 (306), BWV 212 (321), BWV 245 (808). Every other
metre-changing movement -- 63 of the 1102 change metre somewhere -- has a window one bar length
governs, and is kept.

**Eleven admitted entries now carry a window metre their head signature does not state**, all of
them previously mislabelled: BWV 1041, 1066 (x3), 1067, 1069, 212, 225, 230, 24 No.1 (mvt 51) and
1066/710, which was the vocabulary's only 2/8 entry and is a 3/2 close.

**The accepted cost did not materialise.** Losing 212.4 was ruled acceptable because it was the
sole three-voice major close in 3/4. It was the sole one the nvoice census reached; the DRAW's own
pool is wider, and `final_drawable(major, 3/4, voice_count=3)` is still true at every surface it
was true at before -- the three-voice 3/4 major walk yields 6 finals at a 16th surface (BWV 796,
212, 51, 1027, 529, 916) and 4 at an 8th. Nothing lost a close it had.

`tools/nvoice_finals_census.py` was updated with the miner: it calls the new
`extract_bach_finals.movement_gesture`, and its candidate query no longer filters on
`tMovement.time_num`/`time_den` -- comparing the re-extracted GESTURE's metre instead, since an
entry's metre is no longer the head signature and filtering on it would make all eleven of the
above unresolvable by construction. Its BAR ARITHMETIC section, which recorded the defect as live,
now records it as fixed.
