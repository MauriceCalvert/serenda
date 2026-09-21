## 2026-09-21 (18:55) — #0493: the countersubject mine's metre filter is on the wrong table

Measured the mine's own 54 windows split BY METRE (420 whole beats), to answer the finding's own
question: are Bach's 3/4 countersubject figures the 4/4 population on three beats, or a distinct one?

THREE pre-specified stratified permutation tests, Bonferroni 0.05/3:
  T3 beat_patterns -- the table the miner FILTERS to 4/4 -- p = 0.2116 (3/4) / 0.1557 (3/4+2/4):
     NOT distinguishable. The slot placement inside a crotchet beat is metre-invariant.
  T2 figures_by_attacks -- POOLED over every metre -- p = 0.0073 / 0.0053: DISTINCT.
  T1 beat_attacks -- POOLED -- p = 0.0326 / 0.0078: DISTINCT over 3/4 + 2/4.
The conditioning variable (the ANSWER's own attacks per beat) is indistinguishable, p = 0.1187, so
the countersubject's own behaviour is what differs, not the subject's.

So the filter is on the wrong table, and the obvious fix -- mine 3/4's beat_patterns -- would change
nothing material. 61 of Bach's 244 crotchet beats (25.0%) are discarded by a metre test standing in
for a beat-length test, and the tables that genuinely need a metre key are the pooled ones, where the
corpus cannot pay for the split (3/4 gives 47 beats against 4/4's 183, largest bucket 19).

P4, the grid question the finding says is owed first, is ANSWERED and negative: a compound beat is a
dotted crotchet, 6 sixteenths, and Bach strikes it on the 16th grid in 54 of 55 (1.8% off grid)
against 4/4's 13 of 180 (7.2%). The only grid hazard in the corpus is 3/8's two-sixteenth beat at
8 of 57 (14.0%) -- a SIMPLE metre, not the compound one the finding feared.

Also corrected: the finding's headline is stale. master refuses on metre[1] != 4, not metre != (4,4);
the 3/4 line frame is swept and prized in data/counterpoint/imported/3-4_4bar_bar_2v_line/. And
cs_build_rhythm's caveat had the two halves the wrong way round -- it called the pooled sibling
tables the safe side. Fixed in the same commit.

LEFT OPEN: the fix lives in analysis.device.extract_countersubject_tables plus a regenerated mine,
and the owed ruling is not "which metres" but which KEY each table takes -- the pattern table wants
more pooling, the figure and attack tables want less. Nothing in counterpoint.cs_build_* can carry it.
