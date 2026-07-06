---
id: 139
slug: descending-ground-seam-parallel
severity: low
scope: src/figuration/ground_renderer.py
rules: [D013]
blocked_by: []
disposition: open
---

# The variation renderer's cycle-seam parallel avoidance is not robust to a descending ground

genre_taxonomy.md Phase 3 parameterised the variation ground per genre (the `ground:`
field): a chaconne keeps the default harmonic ground (i-iv-V-i), a passacaglia gets
a recurring bass ground. The passacaglia ships on `[1, 4, 7, 5]` (i-iv-VII-V), which
is fault-clean 25/25 across the key/seed sweep. But the ICONIC descending lament
tetrachord `[1, 7, 6, 5]` (i-VII-VI-V) is only 20/25 clean: the remaining 5 throw a
`parallel_perfect` (a parallel octave) at a cycle SEAM.

The variation renderer (`ground_renderer.render_variation`) threads the previous
cycle's closing (bass, melody) as `prev_seam` so the next cycle's opening anchor
stays parallel-clean. That avoidance was tuned for the chaconne's RETURNING ground
(each cycle ends back near the tonic); a steadily DESCENDING bass moves the seam
differently, and the composed melody's cycle-opening note occasionally forms a
parallel octave with it.

## Repro

`python -c "from driver import compose; compose({'genre':'passacaglia','home_key':'Am','seed':42,'ground':[1,7,6,5]}, total_bars=32)"`
-> one `parallel_perfect` fault (bar ~22 seam). The `[1,4,7,5]` ground the preset
ships is clean; this finding is only about widening the descending-ground case.

## Fix

Extend the melody pass's seam anchor (`ground_renderer._melody_pass` /
`_aim_anchors`) to test the parallel against the descending bass motion across the
seam, not only the returning case -- prevention at source (D013), never repair.
Then the descending lament tetrachord can ship as the passacaglia's ground.
