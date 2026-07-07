---
id: 139
slug: descending-ground-seam-parallel
severity: low
scope: src/figuration/ground_bass_walk.py, ground_variation_passes.py, ground_renderer.py, data/genres/passacaglia.yaml
rules: [D013]
blocked_by: []
disposition: implemented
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

## Resolution

**Refined diagnosis.** The parallel is NOT at a cycle-to-cycle seam (those are
already guarded by `_ground_anchor` + `prev_seam`); it is at the
variation-body -> CADENCE seam. The `render_cadence` stamp is a template and is
seam-BLIND (only `render_episode` receives prev/next seams), so it cannot dodge
the incoming vertical. The last variation note bare-octave-doubles its held bass
(Am: 67 over 55), the PAC stamp opens on another octave (62 over 38), and the two
octaves in similar motion are parallel octaves. It is deterministic per KEY
(seed-independent -- the variation is computed from the cycle index, not
seed-drawn): every seed for a key reproduces the identical parallel; ~2 of 5 keys
overshoot on the lament.

**Fix (prevention at source, D013).** Added `ground_bass_walk._seam_safe_close`,
the closing analog of `_ground_anchor`'s opening guard: on the FINAL variation
cycle (the one abutting the cadence), the closing note is held OFF a bare
octave/unison/fifth above the held bass -- moved to the nearest chord tone forming
a third/sixth. A parallel perfect needs a perfect interval on BOTH sides, so an
imperfect close cannot parallel into ANY cadence stamp (cadence-agnostic; no
cadence data threaded, no coupling). The ground is sacred, so the MELODY yields --
the same discipline as the opening guard. Wired through
`ground_renderer.render_variation` -> `_melody_pass(is_final_cycle=...)`.

**Ship.** `data/genres/passacaglia.yaml` now ships the iconic descending lament
`[1, 7, 6, 5]` (i-VII-VI-V). EAR-GATE: this changes the passacaglia's default
sound from the former `[1, 4, 7, 5]` -- flagged for the operator's audition.

**Verified:** `[1,7,6,5]` and `[1,4,7,5]` both 0 parallel_perfect across 80
renders each (12 keys x seeds 42-51); 0 error-severity faults; chaconne default
unaffected. `variation_test.py` 17/17 (incl. two new falsifiable tests: the guard
moves a bare-octave close to imperfect + leaves a third untouched, and the lament
passacaglia composes seam-clean). lawcheck clean on all touched files (helper
placed in `ground_bass_walk` to keep `ground_variation_passes` under the M008
cap). Also fixed two pre-existing stale `_ground_spans(...)` test calls (missing
the `ground=` arg added in the taxonomy merge) and the file's pre-existing L019
em-dashes.
