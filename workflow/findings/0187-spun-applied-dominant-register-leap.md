---
id: 0187
slug: spun-applied-dominant-register-leap
severity: medium
disposition: open
scope: src/figuration
rules: [D013]
blocked_by: []
---

# prelude_fortspinnung seed 1007 leaps 27 semitones in the spun upper voice

`tests/spun_applied_dominant_test.py::check_figure_has_no_gross_register_leap` composes
`prelude_fortspinnung` across a seed/key sweep and asserts no adjacent voice-0 leap
exceeds two octaves (24 st). Seed 1007 / key C produces a **27-semitone** leap:

```
AssertionError: seed 1007/C: figure leaps 27 st (> 2 octaves)
```

## Status

Pre-existing, newly **exposed** (not caused) by
[[0186-gestureseed-missing-minor-affinity-field]]: before that fix the genre crashed in
`melody_head` before this test could run, so the gate was red-via-crash on `master`
(74c4d55). With the genre now composing, the underlying spun-figure register issue is
visible. Relates to the incomplete "spun applied dominants" work (needs the spun-texture
grid pass) and the standing register-overflow theme (cf. #0160 voice-0 overflow).

## Repro

```
python tools/compose.py --genre prelude_fortspinnung --home-key C --seed 1007 --out <dir>
```
then measure the max adjacent leap of voice 0.

## Fix direction (not built)

Root-cause the spun upper-voice register seat for the applied-dominant / spun-gesture
family: the octave placement of successive spun cells is not clamped to the ≤2-octave
adjacency budget the checker/gate expects. Fix at the register-seat source (where the
spun cell is octave-placed against the prior peak), not by post-hoc clamping. Out of
scope for the verb→figure rename and the minor_affinity fix; filed for its own pass.
