## 2026-08-02 (17:55) — Campaign gate corrected: Stage 0 + the rebuild, not the finished pipeline

The harmonic grammar campaign named its own prerequisite two ways, two sentences
apart: "to be launched when the analysis pipeline and a fresh canonical.db are
ready", and "That plan's Stage 0 is the gate section 3 below waits on". Five
stages apart in schedule, in the same paragraph.

Section 2.2 justified the larger reading with a claim that does not survive a
walk of the other plan's stages. It lists the three layers the campaign needs
and finds all three unfit -- tHarmony.function 23.7% "other", tKeyArea
confidence max 0.4 corpus-wide, tCadence confident in 29 of 49 preludes -- and
concluded "hence the ruling to finish the pipeline first". But:

  Stage 0    fixes the catalogue (genre, ordinals, containers)
  Stages 1-2 fix the harness READER (#0255, #0256, #0257, #0258)
  Stage 1.3  SURFACES the Tier-2 layers with method + confidence beside each
             value -- which exposes the confidence without raising it
  Stages 3-6 vocabulary, interpretation, round-trip, composability

No stage re-labels `tHarmony.function` or re-derives `tKeyArea`. The pipeline
plan concedes the point in its own stage-1 caution: reading the Tier-2 layers
"buys harmony and cadence, not form".

Those two repairs are the campaign's OWN step 1. A1's gate is a cadence detector
firing on >= 90% of preludes; A2's is `other <= 0.05` corpus-wide. They ARE the
repairs the campaign was waiting for someone else to make. And the campaign
reads canonical.db by direct query -- every figure in its section 1 was obtained
that way -- so it never consumes the harness the later stages fix.

WHAT THE WAIT ACTUALLY IS: Stage 0 plus the single rebuild, because rows A1-A4
and A6 measure against movement ids and genre slices the rebuild moves. Nothing
beyond that.

WHAT BLOCKS IT: one operator ruling, not a build -- #0252 rule 1 (complete-list
join, needs 227 catalogue records that assert nothing the work genre already
says) versus rule 2 (work-genre inheritance, no new records, carries genre to
189 of 230 movements and takes coverage from 513 to 702 of 1,322). Under the
hard ordering that #0261 lands BEFORE rule 2, or 88 silent mislabels become a
`--genre prelude` slice containing fugues. This is now stated at the top of the
campaign so the schedule is not re-derived from scratch next session.

Corrected in four places in the campaign (status line, prerequisite paragraph,
2.2, and section 3's scheduling line) and in the reciprocal sentence in
analysis_pipeline_completion.md's "What consumes this plan", which asserted the
campaign "needs the cadence, key-area and function layers this plan repairs".
Fixing one side only would have left the two docs contradicting each other --
the same drift defect one level up.

Documents only, no behaviour change. Checked first that the in-progress
s/analysis-pipeline worktree holds neither file (it is 14 files of stage-1 work
plus a new tier2_report.py, none of them docs), so this cannot collide.
