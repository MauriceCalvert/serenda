---
id: 106
slug: natural-brass-harmonic-series
severity: low
scope: data/instruments (trumpet_natural, horn_natural), src/forces/playability.py (actuator model)
rules: [D010, A003]
blocked_by: []
disposition: open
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
