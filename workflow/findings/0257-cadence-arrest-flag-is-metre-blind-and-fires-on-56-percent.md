---
id: 0257
slug: cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent
severity: medium
disposition: implemented
scope: src/analysis/form/form_windows.py, src/analysis/form/form_digest.py, src/analysis/workflows/form.js, tests/analysis/form_digest_test.py
rules: [E007, L002, L017]
blocked_by: []
---

# The form digest's CADENCE/ARREST flag is a metre-blind absolute-duration test — it fires on 56% of windows and 25x more often in 3/2 than in 3/8, while `form.js` teaches it to the agent as a phrase/section close

## Problem

The form digest names a structural layer, `CADENCE / ARREST windows`, and the form workflow's
preamble tells the interpreting agent what it means. The flag behind it was never calibrated:
no threshold study, no fixture, no fire-rate measurement anywhere in the tree. It fires on more
than half of all windows, which carries no information, and what it actually responds to is the
time signature.

## Repro

```bash
tools\analyse.cmd --work-genre prelude-and-fugue --ordinals 1 --name arrest
```

Counting fires straight out of the digests: **77 digests, 1,053 windows, 585 flagged = 55.56%**,
19 movements with every window flagged.

**BWV 846 prelude** (`form/1562.txt`) — 9 of 9 windows flagged, so the marker distinguishes
nothing:

```
CADENCE / ARREST windows (long note or sparse): b1 b5 b9 b13 b17 b21 b25 b29 b33
```

**BWV 847 prelude** (`form/1140.txt`, 39 bars, 10 windows) — the opposite failure. One window
flagged, and it is not the one holding the final cadence:

```
CADENCE / ARREST windows (long note or sparse): b25
```

```sql
SELECT bar, onset, type, is_final FROM tCadence WHERE movement = 1140;
-- 28|27.0|plagal|0
-- 34|33.0|IAC|0
-- 39|38.5|IAC|1      <- the final cadence, in an unflagged window
```

## Root cause

`src/analysis/form/form_windows.py:16` and `:109`:

```python
 16: _LONG = 0.5           # a note >= a half note = an arrival/pedal
109:                       cadence=any(r.duration >= _LONG for r in win) or npb < 3)
```

`_LONG` is an ABSOLUTE whole-note threshold and `npb` is notes divided by the fixed
`WIN_BARS = 4` (line 15), so **neither term knows the movement's bar length.** In 3/2 or 6/4
(bar = 1.5 whole notes) an ordinary bass note that changes once per bar has duration 1.5 and
trips the test in every window; in 3/8 (bar = 0.375) even a note held a full bar cannot trip
it. The comment on line 16 is the entire calibration.

**Aggravating:** on the canonical corpus `Row.duration` is the INTER-ONSET INTERVAL, not a
notated length (`canonical_reader.py` docstring: *"`Duration` is derived from the inter-onset
interval, so where an actuator is polyphonic a held note carries a truncated one"*). So the
test is really *"does any stream in these 4 bars move slower than a half note"* — a harmonic-
rhythm/texture property that is near-constant within a piece. That is why 22 of 77 movements
carry a flag that is constant across the whole piece, and why the sparse branch is vestigial.

**How it is presented.** `form_digest.py:42` renders it as a named structural layer, and
`src/analysis/workflows/form.js:28` teaches it:

> the CADENCE/ARREST windows (a long note or sparse texture = a phrase/section close)

## Blast radius

**`--work-genre prelude-and-fugue --ordinals 1`** — 77 movements, 1,053 windows:

- 585 flagged = **55.56%**.
- **19 of 77** movements flag every window; **3 of 77** flag none; **22 of 77 (28.6%)** carry a
  flag that is constant across the whole piece and therefore locates nothing.
- 31 of 77 fire on ≥75% of their windows.
- **16 of 77 (20.8%) do not flag the window containing their own final cadence** — including
  BWV 848 prelude (movement 1566, final bar 104, ZERO windows flagged in 26).
- Branch attribution: long-only 573, sparse-only 3, both 9. The sparse branch is vestigial.

**The decisive measurement — the fire rate is a function of the time signature:**

```
bar >= 1.5 whole notes :  78 of  88 windows flagged (88.6%)
bar <= 0.5 whole notes :   3 of  86 windows flagged ( 3.5%)
```

A **25.4x spread driven by the metre alone.**

**A second family, to show it is not prelude-specific:** `--genre allemande` — 19 barrable
movements, 151 windows, 61 flagged (40.4%), 8 of 19 constant.

## What is NOT the evidence

Comparing the flag against the corpus's `tCadence` layer is worth stating but is **not** the
headline, because `tCadence` is itself an uncalibrated heuristic (`method` is `'degree-arrival'`
for all 3,903 rows) — for BWV 846 it emits 45 cadence rows in 35 bars, roughly one per half-bar,
so both layers fire on 9/9 windows there and the comparison is vacuous for precisely the piece
that shows the defect most clearly. Slice-wide it reads: precision 0.3949 against a 0.2450 base
rate (lift 1.61); against PAC/strength≥5 only, 0.1043 against 0.0693. 354 of the 585 fires
(60.5%) land in a window carrying no corpus cadence at all.

**The load-bearing evidence is the metre breakdown and the BWV 847 counter-case**, neither of
which depends on `tCadence` being right.

## Fix sketch

Either calibrate or delete — both are acceptable, and the choice is the operator's:

- **Calibrate:** thread the movement's bar length (`time_num`/`time_den` are already on
  `vMovement` and already read for the digest header) so the threshold is relative to the bar,
  and ship the fire rate as a measured property. `_LONG = 0.5` is a magic number with a comment
  where a named, derived constant belongs (L002).
- **Delete:** drop the line from the digest and the sentence from `form.js`, and let the Tier-2
  `tCadence` layer serve the question once [#0258](0258-tier2-layers-are-gated-then-never-read.md)
  wires it in. This is the cheaper honest answer, and it is coherent with #0258's direction.

**Whichever is chosen, the rule that generalises:** every retained heuristic in the digest ships
a measured fire rate, or it is not presented to the agent as a fact.

## Reject fixtures (E007)

`tests/analysis/form_digest_test.py:16` asserts only that the string `CADENCE / ARREST` appears
— it cannot fail on this defect and never has.

**Direction 1 — must reject a fire on a non-close.** Synthetic 32-bar 4/4 movement: upper
actuator running continuous 16ths with no rest and no note longer than a 16th, lower actuator
changing once per bar (IOI = 1.0 whole note), one genuine arrival in the last bar. HEAD flags
all 8 windows; assert `flagged == [b29]`.

**Direction 2 — must reject a miss on a real close.** Synthetic 3/8 movement (bar = 0.375) whose
phrase ends are dotted-quarter arrivals (duration 0.375 — a FULL BAR in that metre) preceded by
a rest, at bars 8, 16, 24, running 16ths elsewhere. HEAD flags NOTHING; assert
`flagged == [b5, b13, b21]`. Any metre-blind absolute threshold fails this, which is what makes
it falsifiable rather than decorative.

**Direction 3 — the calibration guard**, over `--work-genre prelude-and-fugue --ordinals 1`,
all three bounds, each violated by HEAD today:
(a) fire rate ≤ 0.25 — HEAD is 0.5556;
(b) the flag may be constant across every window of at most 2 of the 77 movements — HEAD is 22;
(c) every movement's final-cadence window (`tCadence.is_final = 1`) must be flagged — HEAD
misses 16.

A "flag everything" implementation passes (c) and fails (a)+(b); a "flag nothing" implementation
passes (a) and fails (b)+(c). Both degenerate directions are closed.

If the resolution is DELETION, the fixture becomes a grep-style guard: the digest must not emit
a `CADENCE` line and `form.js`'s READ must not assert a cadence semantics, with a fixture digest
carrying the old line that the checker rejects.

## Adjacent

`homo` in the same digest line is a MEASUREMENT, not a heuristic — the share of the longest
actuator's onsets coinciding with another's (`form_windows.py:101-102`), defined and
reproducible, no threshold. It is not part of this finding. The `~bX` return marker IS a
heuristic and is [#0259](0259-return-marker-invents-da-capo-returns-in-preludes.md).

## Resolution

**Deleted** @b9658f70 -- the cheaper honest answer the finding offers, and now the coherent one
because #0258's Tier-2 reporting phase landed in the same commit, so the deletion leaves an
ANSWER rather than a silence.

`form_windows` no longer computes the flag, `WindowStat` no longer carries it, `form_digest`
no longer prints the `CADENCE / ARREST` line, and `form.js`'s READ no longer teaches it as a
phrase/section close. In its place the digest names where the question IS answered, and
`tier2/<id>.txt` answers it from `tCadence` with the `method` and `confidence` beside every
value -- which is what makes a reader able to weigh it rather than take it.

The reject fixture is grep-level (`check_the_deleted_markers_stay_deleted`), because the defect
was never numeric: the digest rendered an uncalibrated flag as a named structural LAYER. The
old smoke test asserted `"CADENCE / ARREST" in text`, which is exactly why it could never fail
on a flag firing in 55.56% of windows.

**The governing rule is written into the module** (`form_windows`' docstring) and applied to the
survivors: `homo` and `bass_pc` are MEASUREMENTS with no threshold and nothing that fires, so
they publish no rate; `feature_calc.imitation_lag` is the one surviving heuristic and its rate
is measured and recorded there -- **30 of 76 (39.5%)** on
`--work-genre prelude-and-fugue --ordinals 1`.
