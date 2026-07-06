---
id: 131
slug: accompaniment-attacks-lock-to-the-lead
severity: medium
disposition: open
scope: src/figuration/fortspinnung (bass_engines attack placement; dialogue follower)
rules: []
blocked_by: []
---

# accompaniment attacks lock to the lead's grid -- the composed "elbows"

## Repro (measured 2026-07-05)

`fortspinnung_C_43.mid` (concert_step, seed 43, ZERO humanisation -- flat
velocity, 100% gates): **68% of bass attacks (123/181) land exactly on a lead
attack**. The real BWV 846 opening (samples/bach/521_bwv0846_01.note, 128
notes, 3 voices): **zero** simultaneous onsets -- Bach staggers every entry
(the held C4 enters on the beat, the held E4 an eighth later, the run alone).

Operator ear-verdicts that isolate this cause: the zero-humanisation render
through the exonerated chain (real Bach through the identical
Zell/Werckmeister/415 chain = "correct") was still "harsh, over-emphasised,
beginner with elbows" -- with velocity flat and gates seamless, the only
emphasis left is the COMPOSED simultaneity: on a harpsichord every
coincident two-note strike is a doubled pluck = an accent. A beginner plays
hands locked; a harpsichordist displaces.

## Cause

The accompaniment engines (bass.py / bass_engines.py: held / sparse / pulse /
walking / ornament) and the dialogue follower place their attacks ON the
metric grid the lead's running 16ths already occupy, by construction. Nothing
in the texture vocabulary can displace an accompaniment attack off the lead's
onset; the humaniser's 28 ms melodic lead only flams the coincidence, it
cannot remove it.

## Fix direction (design, its own session)

~~A displacement scheme~~ -- REJECTED BY EAR (2026-07-05 late): the +1/32
whole-bass displacement preview (`fortspinnung_C_43_stagger.werck3-a415.wav`)
was judged "plinky, harsher" -- shifting attacks off-grid DOUBLES the attack
moments per beat instead of removing emphasis. Bach's actual device is FEWER
attacks: held voices with staggered ENTRIES (each held note attacks once per
half-bar; the run is the only moving voice). Revised direction: reduce
accompaniment attack DENSITY -- longer holds, single broken entries,
pulse/walking reserved for moments that earn them -- composed, deterministic,
per-texture data (A003), not a humaniser nudge and not displacement.
Related same-evening measurement: ours 22 attacks/bar vs 846's 16.
