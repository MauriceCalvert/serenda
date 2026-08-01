---
id: 0236
slug: literal-repeat-exempts-only-period-1-pedals-so-real-bach-figuration-is-flagged
severity: medium
disposition: open
scope: src/checker/repetition.py, src/checker/repetition_scan.py
rules: [E007, D012]
blocked_by: []
---

# `literal_repeat` flags real Bach: its bariolage exemption reaches only period-1 pedals

`checker/repetition.py`'s own docstring states the exemption it intends:

> Literal per-voice loops are near-absent in real Bach; the residue is pedal points and
> **bariolage** (a single reiterated pitch, period 1) which `_MIN_PERIOD_EVENTS` exempts.

The parenthesis is where the two halves part company. Bariolage is not period 1 -- it is the
rapid alternation of a held pitch with a moving one, and Bach writes it with a period of 2 or
3. The code exempts only the period-1 pedal, so the figure the docstring names as the thing
to spare is the thing it catches.

## Repro

After the #0235 ornament collapse, four `literal_repeat` errors remain over the 15 two-part
Inventions, and all four are on-grid figuration -- quavers and semiquavers, not ornaments,
so no ornament pass can or should touch them:

```
tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention
  BWV 774 v1 bars 6-10   3-event cell x4   [57, 45, 57] @ 1/8   -- octave drum, 12 semitones
  BWV 774 v0 bars 47-51  3-event cell x4   [74, 74, 62] @ 1/8   -- octave drum
  BWV 783 v0 bars 13-14  4-event cell x5   [76, 80, 76, 73] @ 1/8  -- arpeggio figure
  BWV 783 v0 bars 14-15  4-event cell x5   [73, 76, 78, 76] @ 1/16 -- arpeggio + neighbour
```

BWV 774's two are bariolage exactly as the docstring means it: two distinct pitches an octave
apart, one reiterated against the other. BWV 783's two are arpeggiated figuration over a
static harmony.

`_HARD_OSCILLATION_MAX_DISTINCT = 2` already spares a 2-distinct-pitch cell -- but only when
it spans fewer than `_MIN_LOOP_BARS = 3` bars, and Bach's drums run five. A cell with more
than 2 distinct pitches (BWV 783's four) is caught at any span at all.

## Why it is not fixed inside #0235

An ornament pass that ate these would be over-collapsing, which is the failure mode #0235
exists to avoid: they are written ON the composed grid, and the categorical cut that makes
the ornament detector safe is precisely that ornaments are written below it. Widening the
ornament detector to reach them would destroy real material. This is a second cause and takes
a second fix (A007: one cause, one fix -- not one detector stretched over two).

## What a fix must not do

The gate's value is that it rejects the collapsing generated tails without rejecting real
Bach; the 2026-07-04 study (250 real Bach pieces vs 18 flagged generated preludes) is the
evidence for its current shape. Any relaxation ships with that study re-run, and with a
reject fixture holding a generated ostinato the relaxed gate must still catch (E007). A
change that merely raises `_MIN_LOOP_BARS` until these four go quiet is the tuning
`way_of_working.md` forbids.
