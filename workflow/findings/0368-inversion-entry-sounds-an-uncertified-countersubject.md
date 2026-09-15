---
id: 368
slug: inversion-entry-sounds-an-uncertified-countersubject
severity: medium
disposition: open
scope: planner.entry_planner_lines
rules: [D012]
blocked_by: []
---

# An inversion entry sounds the countersubject against a subject it was never certified with

## Problem

Bob, blind, on `compose --genre invention --seed 1` (G major, 34 bars, 0 errors, 2026-09-15): at every
inversion entry -- bars 9, 18, 21, 27 -- the two voices rub a step apart on consecutive semiquavers on
beat 3 (bar 9: F♯5 over G2, then G5 over F♯2; parallel 9ths in bar 18; parallel 7ths then 9ths in bar
21). His words: the countersubject was built for the upright subject and does not fit the flipped one.

It does not depend on the subject drawn. The same brief on the pre-2026-09-15 1-bar library (a
different subject) plans the same four inversion entries at the same bars, and the checker reports
parallel perfects inside three of them:

```
bar 9  beat 3.5   parallel octaves  E5/E4 -> F#5/F#4
bar 9  beat 4.75  parallel fifths   D5/G4 -> E5/A4
bar 21 beat 3.5   parallel octaves  G5/G3 -> A5/A3
bar 27 beat 3.5   parallel octaves  E5/E3 -> F#5/F#3
bar 27 beat 4.75  parallel fifths   D5/G3 -> E5/A3
```

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --seed 1 --out <dir>
```

Read the `.trace`: `L2 Entry bar 9 G inversion voice=0` (and 18, 21, 27), then the fault list.

## Root

- `planner.entry_planner_lines._line_for_voice` gives the non-lead voice `pair.cs1_*` under
  `inversion`, and `entry.entry_renderer_treatments._emit_inversion` sounds that line under
  `_inverted_degrees(pair)` -- the subject melodically inverted.
- The DCP library certifies S x CS1 (`invertible_at`, double counterpoint: the voice exchange) and
  S x inv(S) (`inversion_stretto_offsets`, the mirror stretto). Nothing certifies CS1 x inv(S). So
  every inversion entry sounds a vertical combination no gate ever checked. #0009 named the mechanism
  in 2026-06 (cs1, built contrary to the subject, moves largely parallel to the inverted subject).
- `planner.entry_planner_build._build_entry` renders the treatment across the anchor grid and keeps
  the least-faulty anchor, AS planned (no treatment fallback, operator ruling 2026-08-24). E010 gates
  errors only, so these parallels pass as warnings, and the stepwise 7th/9th exchanges Bob hears are
  not checker faults at all.

## Open questions for the fix session

- Where the guarantee belongs. Certify CS1 x inv(S) at the sweep, as a profile field the planner
  queries before it schedules `inversion` (the way `inversion_stretto_offsets` gates the mirror
  stretto), or solve a counter-line for the inverted subject. Not a planner substitution to another
  treatment: fallback is a sin.
- D012 says parallel fifths/octaves are reported as errors; the checker tiers these as warnings.
  Confirm the tier before designing against it.
