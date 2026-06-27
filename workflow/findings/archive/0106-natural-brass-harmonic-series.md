---
id: 106
slug: natural-brass-harmonic-series
severity: low
scope: data/instruments (trumpet_natural, horn_natural), src/forces/playability.py (actuator model)
rules: [D010, A003]
blocked_by: []
disposition: implemented
---

# The natural-brass actuator model expresses range but cannot express the harmonic-series pitch lock

## Repro / evidence

`data/instruments/trumpet_natural.yaml` and `horn_natural.yaml` were added
to complete the Baroque instrument library. Both are valveless: a natural
trumpet or horn sounds **only the harmonic series of its fundamental** — a
fixed, gapped pitch SET (diatonic only high in the clarino register, widely
spaced low down), not a continuous chromatic compass.

The actuator schema (`forces/playability.py`, playability.md §7) models a
wind as a `monophonic` actuator with a continuous `range: [lo, hi]`. That is
the whole of the constraint it can express. So:

```
trumpet_natural: range [62, 86]   # D4..D6, the harmonic SPAN in concert pitch
```

says only "any pitch from D4 to D6 is reachable" — which is false for a
natural trumpet: F4, G#4, A#4, B4, … are not in the series and cannot be
sounded, yet nothing in the model rejects them. A generator scoring this
instrument would emit chromatic lines the instrument physically cannot play.

This is the same class of gap the docs already record for **transposition**
(playability.md §6, §10: modelled-but-unused): the instrument is honestly
declared with a real sounding `range`, but a constraint specific to it has no
consumer. It is **inert today** — no genre's `forces:` or ensemble scores
natural brass (`data/ensembles/`, `data/genres/`), so the model never emits a
brass note. The two files carry an explicit in-file MODELLING LIMIT comment
pointing here so the gap is loud, not silent (CLAUDE.md: a doc/code
disagreement that cannot be fixed in the same commit is filed, not left
silent).

## What a fix requires

A new playability constraint the generators **prevent** and a guard
**detects** (D010): a per-instrument *allowed pitch-class/harmonic set*
(keyed to the crook/fundamental), checked the way `_check_ranges` checks the
range fault today. That is a real feature, not a data tweak — it needs:

- a schema field (e.g. `harmonics: <fundamental>` or an explicit pitch set)
  on the actuator, validated by `validate_instrument_data`;
- a consumer in `forces.playability` (a `harmonic_veto` beside `leap_veto`);
- a generator-side preventer so brass lines are written onto the series, not
  merely vetoed after the fact (D008: fix at source, no downstream repair);
- a fixture it must reject (an off-series brass pitch), per the falsifiable-
  validator rule.

Until then natural brass is **expressed-and-ranged but not idiom-enforced** —
safe because unscored, and must not be scored by a generator without this
constraint in place.

## Notes

The slide brass (`sackbut_*`) and the lip-blown-but-fingered `cornett` are
**fully chromatic** and need none of this — they are modelled correctly by a
plain monophonic range. This finding is specific to the valveless trumpet and
horn.

## Resolution

Implemented 2026-06-27. The harmonic-series lock is now data the model both
expresses and enforces (the guard side, D010); the generator-side preventer
(D008) is deferred to whenever a brass-scoring genre is built, exactly as the
#0075 reach / leap vetoes wait on the chordal solve.

- **Schema field.** `actuators[].harmonics_fundamental` (optional, concert-MIDI
  of the 1st partial) declares the lock. `validate_instrument_data` rejects a
  non-positive fundamental and one that yields no partials within `range`
  (the instrument could sound nothing).
- **Consumer.** `forces.playability.natural_harmonics(fundamental, lo, hi)`
  computes the playable set — partial *n* at `round(12·log₂ n)` semitones above
  the fundamental, intersected with `range` — so `range` now bounds *which
  partials* are reachable, not a chromatic band. `harmonic_veto(pitch,
  actuator)` is the per-note guard (the analogue of the range fault); `can_hold`
  rejects an off-series pitch so the vertical veto enforces it too. Both are
  vacuous (return None / no effect) on every chromatic instrument.
- **Data.** `trumpet_natural` carries `harmonics_fundamental: 38` (D2 — the 8'
  D trumpet, partials 4-16 within [62,86]); `horn_natural` carries `26` (D1 —
  the longer tube crowds the partials, so its top octave is nearly chromatic
  while it stays gapped low). The "must not be scored" caveat is removed from
  both files.
- **Fixtures.** `forces_playability_test.py` adds the rejecting fixtures
  (off-series `harmonic_veto`, off-series `can_hold`, an empty-set fundamental,
  a non-positive fundamental) plus the partial-set / density / shipped-lock
  assertions.
- **Docs.** playability.md §4.4 (the field + consumers), §2 footnote, §7 tables,
  and §10 (#0106 closed).

Inert in the live engine: no genre scores brass, so the veto never fires today
— the same built-but-inert state as the reach / leap vetoes. A brass-scoring
generator must still write lines ON the series at source (D008) before it is
wired; the guard is the safety net, not the substitute.
