## 2026-09-16 (01:43) — #0377 step 1: episode reps now say which path realised them -- and the confirming run shows the re-strike hypothesis was never tested

Step 1 of #0377 was to confirm hypothesis (iv) -- "the re-strike sits on a sixteenth" --
without changing notes, by recording which path realises each episode rep and then
recomposing the two duetto seeds that compose (1015, 1025) against the one that does not
(1002).

Reading the source first sharpened (iv) into (v): two adjacent same-pitch skeleton notes
are separated only when the SCHEDULED LEADER transform satisfies subdivisions[i] >= 2 AND
dur_i >= min_input_duration for the FIRST note of the pair. Duration alone is not the
property -- the note's INDEX matters, because subdivisions is indexed by position
(diminish_one subdivides index 1 only, diminish_two indices 0 and 2, diminish_aggressive
0-2). (v) reproduced all seven outcomes in the recorded table and also explained what (iv)
could not: why the refusals fall at different reps (transform_schedule is per rep).

The diagnostics: render_repetition._realised records, for every realised rep, the bar, the
rep index, the episode's skeleton source (the L2 Episode plan line carries only bars and
keys), the fragment length, and the path that seated it -- certified exchange, compound
carrier, plain arpeggio, or transform <leader>/<follower>. The winning transform pair rides
on _LoopWin.transform_name, a defaulted field. It wraps the RETURN VALUE rather than tracing
beside each return because _render_repetition is at the M008 function cap: measured directly
and differenced against master, _render_repetition stays at 30 of 30 and nothing was added to
render_certified_arpeggio.py, which is at the module cap.

P0 held: 1015 and 1025 are byte-identical to master, .note and .mid. P3 held: 1002 refuses
identically. But P1 and P2 held VACUOUSLY. Of 162 realised reps, exactly TWO reached the
transform loop -- both in 1025, both on non-kadenz skeletons. Every kadenz rep of both
composing seeds (16 in 1015, 32 in 1025) was realised by the compound carrier. (v) describes
what happens after both carriers decline; the run never reached that state at a kadenz rep,
so it tested nothing, and the falsifier P4 could not have fired. The predictions were
malformed: a disjunct the carriers satisfy for free cannot come out false. Same defect as
#0389's P5, written the same day.

What the run does establish redirects the finding. 1015 and 1025 do not compose because
their re-strike is separable -- they compose because the compound carrier seats every kadenz
rep, so the solver never meets the re-strike. And 1002's own trace undercuts (iv): both its
transform attempts are original/original, the scheduled pair at that rep, which subdivides
nothing at any duration. So that refusal is caused by the schedule, not by the sixteenth.

Consequence: the proposed fix (a), refusing a re-striking zone at _select_skeleton, would
rewrite 48 kadenz reps in these two seeds alone that the compound carrier realises today, to
chase five refusals. Any fix should be scoped to the state where both carriers have declined.

Stopped there, no fix designed. The diagnostics land because they change no notes and they
are what made all of this readable.
