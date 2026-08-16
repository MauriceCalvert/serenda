## 2026-08-15 (19:09) — Restore prelude_fortspinnung; the fortspinnung TEXTURE did not survive the re-mine

Operator asked to recompose publish/001 (fortspinnung) on the current engine, then
redirected to publish/011 (prelude_fortspinnung), which he liked.

WHAT 011 ACTUALLY WAS. Not the tower. 011 ran composition_model: device_schedule +
realizer: vm -- the CURRENT prelude route. Its circle-of-fifths character is the
D.sequence.down device ("spin the cell down the fifths"), which is alive in device_isa,
in grammar_load's legal set, and fires 208 times across the promoted grammars. Nothing
it needs was excised. My first reading of 011 as "also dead" was wrong: I read
genre: prelude_fortspinnung + schedule_type: fortspinnung and assumed the route went
with them.

(001 by contrast is genuinely unrecomposable: genre culled at ca21c0b0, Form `figuration`
dissolved at T10, idiom `fortspinnung` was a one-line pointer at the tower -- see
figuration.py _idiom_delegate pre-eef62753 -- and affect `Full` purged at f97b8050.)

RESTORED. data/genres/prelude_fortspinnung.yaml, recovered from ca21c0b0^. By the time it
was culled it had already been repointed to schedule_type: preludes, so every field
resolves today. Added realizer: vm (the field postdates the cull; 011's own brief carries
it). Composed C/1001 with --borrow-mine preludes: 45 bars, 833 notes, 8 errors
(chord_not_stated / unrooted_arrival -- the VM's known instrument), 0 warnings.
Delivered to d:/downloads/prelude_fortspinnung_C_1001/ (six files).

THREE PREDICTIONS MISSED, all understood, none a bug:

1. tempo_bpm 71, not the ~116 the pre-cull file asserted. #0065 derives bpm from
   term + metre + DENSITY; the old number was measured against the retired 14-piece
   bucket and did not survive the re-mine. Comment corrected in the restored file --
   it now says read the bpm off the run and does not re-assert one.

2. The cell is 15 intervals, [2,-2,2,-3,5,-5,5,-6,5,-5,5,-7,6,-6,6] -- a wide-oscillation
   figure whose gap expands 5->6->7. Verbatim in preludes_cells.yaml, 1 of 46, so a
   legitimate draw. It is the whole of mean_iv 6.34 / stepw0 0.141. Seed 1001 drew
   (-4,-2,1) from the old 14-cell urn; the same seed now draws from a 46-cell urn.

3. THE SUBSTANTIVE ONE. D.trade runs bars 1-31 of 45, so all three sequence devices are
   compressed into bars 32-40. 011 alternated D.trade / D.sequence.down in 4-bar chunks
   throughout. Cause: the preludes slice mined span_bars {D.trade: 32} as the GROUND
   (median residual over 96/96 member paths), where the 14-piece fortspinnung bucket ran
   it short.

   So the pre-cull file's claim that the fortspinnung character is "DRAWN rather than
   asserted by a bucket name" is only half true, and the half that fails is the audible
   half. The TRANSITION edge did survive (D.trade -> D.sequence.down, 26 of 90, still the
   top edge in preludes.yaml). The TEXTURE did not, because one dominant edge does not buy
   an alternating surface when span_bars makes the ground device 32 bars long. Transition
   weights and span_bars are independent mines and this genre needs both to agree.

OUTSTANDING / FOR THE OPERATOR. The genre cannot compose on the VM without
--borrow-mine preludes on every run: preludes.yaml is stamped genre: prelude, and #0292's
gate compares that against the brief's genre. borrow_mine may not be declared in a genre
file (#0292 Q3), so the flag is permanent until either the preludes mine is re-stamped to
cover both prelude genres or prelude_fortspinnung is folded back into prelude as an affect
variant. Not filed as a finding: the right fix depends on whether the operator keeps the
genre after hearing it.

Doc drift fixed in the same commit: runbook S6 claimed only --publish writes a .brief,
contradicting S1's table; a plain --out compose does write one.

NOT auditioned -- Bob/Chaz not run, operator ear pending. Presented as a diagnostic
restore, not a passed audition.
