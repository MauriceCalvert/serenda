---
id: 0155
slug: corpus-tnote-bar-unreliable
severity: medium
disposition: implemented
scope: analysis/form_digest ; gestures/corpus/*.db
rules: []
blocked_by: []
---

# Corpus `tNote.bar` / `beat` is unreliable (mis-computed by the corpus builder)

The per-note `bar` / `beat` columns in the corpus DBs are wrong for most pieces.
`rawOffset` / `Offset` (whole-note onset) and the `vPiece` header metre
(`TimeNum`/`TimeDen`) are correct; only the derived `bar`/`beat` are corrupt. The
whole-piece form digest (`analysis/form_digest.py`) windowed by `tNote.bar`, so its
bar counts, section boundaries, phantom trailing "cadence" windows and tonal path
were distorted for the affected pieces.

## Repro (Bach WTC preludes, `wtc_prelude` work-set — 48 pieces)

Diagnostic: for each note, compare the stored `bar` against the bar implied by the
reliable `rawOffset` and the header metre (`bar = rawOffset // (TimeNum/TimeDen) + 1`).
**31 / 48** WTC preludes carry bar-corrupt notes; `max(bar)` is inflated 2–6×.

Cross-checked against the raw source MIDI with `gestures/tools/midi_to_note.py`
(which recomputes bar/beat from MIDI ticks) on five pieces — the DB is the corrupt
party, not the derivation:

| BWV | metre | DB max-bar | raw-MIDI truth | DB-vs-rawMIDI note disagreements |
|-----|-------|-----------:|---------------:|--------------------------------:|
| 850 | 4/4   | 35  | 35  | 0 / 719  (control: DB clean here) |
| 846 | 4/4   | 145 | 37  | 1 / 549  (a stray pitch-127 end-marker + a rogue `1/4` time-sig meta near the end) |
| 857 | 4/4   | 88  | 23  | 571 / 572 (bars wholesale-scrambled; the same `rawOffset` gets different `bar`s) |
| 874 | 12/8  | 673 | 113 | 3092 / 3092 |
| 890 | 12/16 | 466 | 175 | 3427 / 3504 |

`bar = Offset ÷ (TimeNum/TimeDen) + 1` reproduces the raw-MIDI truth for every metre
(846→37, 874→113, 890→175). The naive `midi_to_note.py` bar hard-codes 4/4, so it is
only right for genuine 4/4 pieces; the metre-aware derivation is the robust one.

## Resolution

`analysis/form_digest.py` now **derives the window bar from the reliable whole-note
`offset` + the header metre** instead of trusting `tNote.bar`
(`analysis/form_windows.py::bar_of` / `rebar`; `_bar_len` reads `TimeNum`/`TimeDen`
defensively and throws on a missing/degenerate metre). The digest is re-barred once at
the top of `digest()`; all downstream windowing (`window_rows`, `window_stat`,
`max_bar`) is unchanged. Falsifiable tests: `analysis/tests/form_windows_test.py`
(pure — corrupt-bar fixtures the code must override) and
`analysis/tests/form_digest_test.py::check_digest_rebars_corrupt_wtc_piece`
(DB-backed — BWV846 must report ~35 bars, not 145, and carry no `b145` window).

### Not fixed at true source (out of the accepted scope)

The root cause — the corpus builder writing wrong `bar`/`beat` into `tNote` — is **not**
repaired here (operator ruling this session: fix scope = defensive re-bar in the
harness, not the corpus builder). Residual risk: any other consumer that trusts
`tNote.bar` on a DB-backed read is still exposed. Known consumers to audit if this
recurs: `analysis/features.py` (`bars_covered`, not currently projected into the
workflow args), `analysis/gesture_features.py`, `analysis/gesture_regions.py`. A
follow-up to repair the builder and re-extract the DBs would let all consumers drop
the workaround.
