## 2026-09-16 (15:04) — SG Session 4 gesture floor built; composed inventions FAIL it

SG Session 4's owed half, on s/sg-ruler-floor (not committed; awaiting operator approval). Design and every number:
docs/Tier3_Design/gesture_floor.md (reproduced by tools/analysis/gesture_floor_measure.py).

(a) Ruler re-validated on canonical.db (its corpus battery read the retired bach.db): MUST-FLAG Bach vs Telemann LOO
85.8% p<0.001; MUST-NOT-FLAG self 50.7%. ORDER holds only for the TONAL histograms (72.6% -> 54.6% scrambled,
p 0.002 -> 0.378); the whole vector survives a contour scramble (81.7%) because the rhythm histograms are duration
shares. tests/gesture_ruler_test.py now reads canonical.db and asserts the tonal collapse.

(b) Decision rule measured before choosing (20-piece sets, 200 draws). NEAREST alone ("nearest region is Bach's")
passed Bach's notes re-ordered into scalar runs 200/200. R2 (no farther than random Bach sets) refused 5 of Bach's 8
genres, his inventions among them, and passed 113/200 Handel sets. Chosen floor = NEAREST AND INSIDE (centre shift,
sampling scatter discounted, no farther from Bach's centre than his farthest catalogued genre; Bach read with his
written-out ornaments signed through canonical_stream, since composed .note files carry none). Floor: random Bach
200/200 pass, 6/8 Bach genres left out pass (inventions with room), Telemann/Handel/Pachelbel sets 0/200,
scrambled/noodled Bach 0/200.

(c) Rejecting fixtures, unit + corpus tier (tests/gesture_floor_test.py), incl. a composed .note/.brief directory of
scale exercises; mutation-checked: dropping INSIDE, dropping NEAREST, the raw distance, and small/withheld genres are
each killed by their fixture.

(d) Composed set: 24 inventions from the complex 1-bar frame, 12 major/minor keys, seeds 1000+21i; 18 produced (6
refused -> #0438: 3 sanctioned L030 episode rejections, 2 emit-gate crossings, 1 pedal band narrower than an octave).
Floor FAIL on both conditions: nearest telemann 2.58 / handel 2.64 / bach 2.67; shift 2.43 vs bound 2.27. Carriers:
melody leap +1.09, turn -0.93, descent -0.86, neighbour -0.85, sequence -0.64; bass repeat +0.61, syncope +0.49.
Error-clean 12 fail the same way. Systemic per piece. Predicted before composing (carriers, shift, verdict held;
NEAREST missed narrowly on the named alternative; refusal count missed). Filed #0437 (which layer carries the texture).

Files: gesture_floor.py, gesture_signed_region.py, gesture_note_set.py, io/movement_genre.py, region_by_unit in
gesture_regions.py, tools/analysis/gesture_floor_cli.py + gesture_floor_measure.py; docs synced (SG design §6,
subject_gesture_first, readmes, runbook §6a, engine FLAGS). Tests: 42 targeted + 15 floor re-run pass; lawcheck and
validate clean. Bob/Chaz not applicable: no generation change, nothing auditioned.
