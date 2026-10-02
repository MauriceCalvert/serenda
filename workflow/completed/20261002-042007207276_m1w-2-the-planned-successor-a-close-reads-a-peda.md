## 2026-10-02 (04:20) — M1w.2 -- the planned successor (a close reads a pedal span's or the closing cadence's first notes)

M1w.2 -- the planned successor. A dialogue span that runs into an adjacent pedal span or into the closing cadence now closes on that span's own first notes, per part. New `planner/spun_line_planned.py`: the pedal span is realized alone and the cadence rendered; both are pure functions of the plan before fill 2. The close reads those notes as it reads a known successor: D013 hard, the class at the seam's grid points, the melodic tiers. The seam checks are factored into `spun_line_problem._seam_check`. Before this, such a close was OPEN, M1w's owed item (a).

Q1 vs M1w.1 (D:\q1\m1w1_after -> D:\q1\m1w2_after, all sets):
- 35 files and 316 of 129,729 note events moved, all spun arches and preludes.
- R38 members: 0 introduced; 6 cured (2 parallel_perfect, 2 metric_parallels, 2 beat_octaves).
- E010: only the inherited, unmoved duetto_G_1000.
- Hand-over census: 0 introduced, 1 removed.

Prediction vs outcome:
- "Only the last bar or so before a pedal or close moves" held for most pieces. F_1014 moved 4 bars, because a chain solved last-first re-plans from its new close.
- The pedal-seam members of 1011, 1012 and 1022 are cured. 1006 had none left after M1w.1.
- B_006's 20-semitone bass leap into the cadence (bars 29-30) did NOT move. The close does read the cadence (term D4), but the cadence seats its bass at D4, above a line at C#3. The close charges any leap over the step cap one `tier` whatever its size, so the lower tiers still chose F#2 -> D4. The remaining cause is the cadence's seat against the span's register (recorded, design_c3.md S17 / STATUS).

Bob, blind before/after excerpts:
- F_1014 b23-32: AFTER better and fit. BEFORE NOT FIT (an eleventh leap into the pedal, b29-30).
- Eb_1011 b25-32: AFTER better and fit. BEFORE NOT FIT (an eleventh leap plus contrary-motion octaves into the pedal).

Tests: tests/spun_line_planned_test.py (new). Targeted spun_line*/spun_lines tests pass.
