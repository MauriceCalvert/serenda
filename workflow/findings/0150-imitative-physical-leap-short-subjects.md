---
id: 0150
slug: imitative-physical-leap-short-subjects
severity: medium
disposition: open
scope: composition_model/imitative / driver_scoring
rules: [L003]
blocked_by: []
---

# Short imitative genres overshoot the harpsichord's physical leap ceiling

After #0149 retired the genre-authored `instrument_profile` (the per-voice
`max_leap` a genre used to cap subjects with), the per-actuator leap ceiling now
comes from the instrument YAML: `data/instruments/harpsichord.yaml` declares
`max_leap: 24` per hand, and the checker's `physical_leap` rule (voice-melodic,
L003 Tier-1 physical bound) rejects any single-voice leap above it. **Short
imitative genres now produce entry-seam leaps of 25 semitones and fail.**

## Repro

```
python tools/compose.py --genre fughetta       --home-key Dm --seed 42   # 1 error
python tools/compose.py --genre fantaisie_canon --home-key Dm --seed 42   # 1 error
```

Both report, at the exposition (`fantaisie_canon`, bar 3.1):

```
[error] physical_leap -- voices (0,): leap 52->77 = 25 semitones exceeds the
        instrument's physical ceiling 24 on voice 0
```

`fughetta` is a **master genre** (this is not a fantaisie-branch defect); it errors
on the same code, so this is a regression surfaced by #0149's retirement, not by the
Telemann fantaisie work. `fantaisie_canon` (a short 18-22-bar imitative genre)
inherits it; the longer `fugue` and `invention` do not error at seed 42.

## Cause

The leap is at an ENTRY SEAM, not inside the subject: the imitative model places the
subject/answer/development entries at chosen octaves, and a low entry abutting a high
next-note produces a boundary leap the model does not clamp to the actuator's physical
ceiling. Raising `opening_octave` does not help (verified 4 vs 5) -- the seam, not the
initial register, is the source. Because `instrument_profile.max_leap` (formerly 12)
no longer caps it, the 24-ceiling is the only guard, and entry placement can cross it
by a semitone or two.

## Fix direction

The entry-octave chooser (entry_planner / entry_renderer) must respect the per-voice
physical leap ceiling when placing an entry's first note relative to the preceding
voice-0 note -- pick the octave that keeps the seam leap <= the instrument's `max_leap`
(the same ceiling the checker enforces, D010: generators prevent, guards detect). One
fix clears both `fughetta` and `fantaisie_canon`.

## Until fixed

Do not publish `fantaisie_canon` (the erroring seed-42 render is unplayable); the other
three fantaisies (moto, cantabile, dacapo) are 0-error. The three-model distinctness of
the set is unaffected -- the canon's grammar and knobs are correct; only the imitative
model's entry placement needs the ceiling clamp.
