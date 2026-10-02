## 2026-10-02 (17:42) — O.1c: the organ trio's close seats each manual at its drawn home (dark)

O.1c, dark: the organ trio's close seats each manual at its DRAWN home. Fault (Bob twice, seed 2 bars 38-39; lane C's T1d.2d run: 4 of 9 manual rubs in the last bar): the manuals huddled in C4-G4, manual I under manual II. Root cause: a 3-voice retrieved final seats per line (cadence_gesture_render._seat_to_compass) centred on the actuator's band; the organ's two manuals share Bach's band [36, 84], so both close lines centred on middle C.

Built: render_cadence / render_retrieved take `homes` (default common.domain_part_homes.NO_HOMES); the per-line seat centres on the part's drawn home where it has one (cadence/close_homes.py, which REFUSES the empty default on a formation that draws homes, so no call site can omit them silently). driver_pipeline.cadence_notes, driver_spans and spun_line_planned draw the homes from the seed (the weave's own deterministic draw); the entry seam passes none (no scoring, so no retrieved final). Only organ_trio and trio_sonata draw homes, both dark.

Result, seeds 1-6 C: manual I's close one octave higher in 6/6 (now above manual II; it was under in 5/6), manual II and pedal unchanged; 0 errors. Bob: seed 2 NOT FIT 5/10 -- the close now 'top line on top, reached by step', manuals 'cleanly layered'; its #1 is the retrieved final's own rhythm (the tonic on beat 3, a weak-beat crotchet end: the final's durations, untouched here); seed 4 FIT 6/10, close 'a proper one'. Released on the targeted class cured.

Gate: Q1 N2,I,X,DA,CN,B,CS,SD vs the O.1b tree: 546 identical. 1675 cadence/final/seam/spun tests green; lawcheck clean (close_homes split out for M008); tests/close_homes_test.py (two must-reject).
