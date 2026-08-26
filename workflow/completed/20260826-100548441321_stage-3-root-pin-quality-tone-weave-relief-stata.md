## 2026-08-26 (10:05) — Stage 3 root-pin: quality-tone weave + relief statability gate -- chord_not_stated 7 to 0

root_pin.md Stage 3 (worktree s/root-pin-canonical, on 26352484). The residual after Stage 2 --
7 chord_not_stated across seeds 1-24, all QUALITY-tone misses (5 dim-fifths on diminished
chords, 2 sevenths) in three textures (parallel, dialogue, suspension) -- is driven to ZERO
with no other fault kind moving (errors 10 -> 3, the surviving 3 byte-identical pre-existing;
warnings unchanged, bar_shape_repeat 7 -> 6).

Two mechanisms, both corpus-grounded and predicted note-for-note before the one confirming
compose:

1. THE WEAVE (realizer/spun_weave.py, applied in _bar_fig_notes on the elaborate path, BEFORE
   the second voice seats): each quality tone the bar's slot owes that the cell's literal walk
   missed takes ONE weak, non-opening onset -- minimal displacement (<= a 4th), stutter guard,
   spelled-compass bounds, envelope widening only on the figure's free side (or <= 2 st toward).
   Strong beats and openings untouched -- the complement of the two failed handoff attempts.

2. THE RELIEF STATABILITY GATE (planner/relief_schedule.py): new corpus measurement
   (measurements S10.4, instrument calibrated to S10 exactly: 78 usable, 5.14% relief) REFUTES
   "never breathe on a seventh" (Bach's relief bars are 42.9% seventh-bearing) but shows a
   breathed quality-bearing bar never starves (median 6 onsets, only 1/86 under 3; every
   1-onset relief bar is on plain harmony). So a drawn relief bar is dropped only when the
   augmented cell leaves the slot's quality tones no weak onset -- rng stream preserved,
   byte-identical elsewhere.

Support: quality_tone_pcs moved realizer/spun_vertical -> theory/chord_spelling (planner and
realizer both read it); _AUGMENT -> common.constants.FIGURE_RELIEF_AUGMENT (the gate must
predict the augmentation); figure_position (was spun_parallel._fig_position) shared via
spun_weave. Tests: spun_weave_test.py (8, incl. must-reject fixtures), relief_schedule_test
extended (3 gate fixtures); 24 targeted tests green; M008 measured directly (weave 77/80,
functions <= 25). Blast radius: 66 of 7,696 note-lines (0.9%), 30 bars in 13 of 24 pieces;
11 pieces byte-identical.

Found in passing -> finding 0332: the second voices' want bias compares NATURAL pcs against
SOUNDING pcs, so an altered dim/aug fifth can never match it (why the dialogue faults sat on
lowered dim-fifths). Checker-throw (Stage 5) stays deferred: weave declines are possible,
anchor_bar-keyed relief is unmapped, sub-bar slots still anchor per bar. UNCOMMITTED --
awaiting operator approval and the ear-gate.
