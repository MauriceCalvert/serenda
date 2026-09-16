## 2026-09-16 (13:55) — Prelude break plan B3: the half-bar clock built, structure held, Bob found B3's own faults -- hard stop, unmerged

Branch `s/prelude-b3` (NOT merged). Prelude break plan step B3, the half-bar harmonic clock.

ANALYSIS (committed 79a879a4): `tools/mine_half_bar_clock.py` -> `data/mined/_corpus/half_bar_clock.yaml`,
91 preludes-slice members, tHarmony per-beat roots with single-beat neighbours collapsed. One-chord bars in
swap dialogue: 4/4 0.13, 2/4 0.32 against 3/4 0.48, 3/8 0.46 with no structural correlate -> triple metres
keep the bar clock. A duple bar whose root falls a fifth into the next downbeat holds one chord 0.60 against
0.21. At a beat-3 change the running figure keeps rhythm and contour but re-fits its intervals (exact 0.07
against 0.76 over one chord).

BUILD: `harmonic_rhythm: half_bar` on prelude, narrowed to `bar` on a metre with no half beat
(theory.metre.has_half_bar); a grid pass after every functional pass splits each plain figuration bar at its
half onto a drawn second chord (planner/harmonic_planner_clock.py, tables planner/half_bar_clock.py), holding
falling-fifth bars and authored whole-bar functions; the spun orchestrator walks chord windows and re-seats
the figure per window; second voices per window (a window start is always struck); draw gate needs an onset
at the half; the trace names both chords and a CLOCK node.

CONFIRMING COMPOSE (one; output\b3_confirm against a fresh master baseline output\b3_baseline): F_2, Eb_5,
toccata_prelude 1-2, prelude_arch 1, invention 1000 byte-identical; Bb_1/Bb_3/Bb_4 keep walk, blocks, break
plan, head, companion verb and every downbeat root; every split bar two triads with the second chord's tone
at the half; 0 errors, 0 chord_not_stated, 0 parallel_perfect. Two misses in the predicted bar list (Bb_1
b25 held as an applied V/V; b23 held so its FREE mark stays). 737 targeted tests green, lawcheck clean.

BOB (blind, neutral names): 0 of 3 FIT. Attributed against the baseline, three fault classes are B3's own:
(1) the mid-statement re-seat -- a whole-bar cell's tail re-opens note-first on the new chord and its skeleton
lands off it (Bb_1 b17-19 F5 over E2, Bb_3 b10 B-flat axis under F, Bb_4 b17 held E-flat over G minor);
(2) the bass leaping to two roots a bar with no tritone veto (Bb_4 b5-6, b11; Bb_3 b3 parallel ninths);
(3) the second chord's context -- a semitone slide into a key seam (Bb_4 b12-13) and repeated draws making
literal halves repeat (Bb_3 b8/9/11, Bb_1 b11-12). Pre-existing faults he also named: the appended close,
#0415 replays, the parallel-sixth return, seam cross-relations.

HARD STOP (way_of_working: first follow-on fault): no second compose, nothing merged. Delivered as built to
d:\downloads\serenda\preludes3 for the operator's ruling: re-analyse the re-fit (root 1) and roots 2-3 into a
second build, or retire the clock. Diagnosis in prelude_break_plan.md S5.3 B3 Outcome and S5.5 row 7.
