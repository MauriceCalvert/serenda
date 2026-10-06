## 2026-10-06 (21:35) — toccata T1 study: the opening is a line alone; the chords are the Adagio's

T1 study, read on the corpus as fixed today (the worktree's rehearsed canonical.db). New tool
tools/toccata_t1_study.py (passages | line | chords): the free line is measured with the solo-cello study's own
mine_cello_prelude_figures.measure_section, imported, cut to bar windows; the tool adds only the passage
finder (>= 8 onsets, >= 90% of slices sounding one note), the landing, and a struck-chord census per S2.2 kind.

Findings (toccata.md S6a): two free-line gestures -- a scale sweep in 32nds (910, 911) and a broken-chord sweep
in 16ths/triplets (913, 914, 915, the closes); compass 31-44 st; landing 7/7 by step onto a one- or two-note
event, never a struck chord. Struck chords in FREE sections 4 of 718 onsets -- the ruled T1 premise ("the
opening, a run with struck chords") is refuted; the run-against-struck-chords texture is 916's concerto (23%
struck, 38 six-note strikes), and in a T1-T3 toccata the chords are the Adagio's (14% struck, 3-6 notes; a
hand 2-3 notes; half doubled, root first; parallel perfects 6% among inner/doubled members, 0% outer; tutti
blocks 77% / 0% outer). Open question put to the operator (S7 item 4): T1 = (a) the line alone, (b) the
line landing into the Adagio's start, or (c) the concerto brought forward.

Corrections found on the way and fixed: 911/2 bars 1-5 are the fugue's first voice alone (Tier-2 subject head
at bar 1, answer at bar 6, compass 13 st), not a second FREE -- S2.2 and toccata_measure.SECTIONS corrected
(FREE n=5, 9 interior cuts, 28 sections); 903/1 is single-actuator and cannot tell a line from a texture --
excluded by rule.
