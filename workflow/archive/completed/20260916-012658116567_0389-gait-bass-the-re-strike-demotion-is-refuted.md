## 2026-09-16 (01:26) — #0389 gait bass: the re-strike demotion is REFUTED -- it trades the hammer for an octave hop

Three strands closed today; one design refuted by its own confirming measurement.

#0389 (gait bass ranked beat by beat, not as a line). Measured Bach first, against the
ten barred two-actuator bourrees in canonical.db, sampled at exactly the offsets
gait_rhythm._strong_beat_offsets returns. That measurement KILLED the finding's own fix
sketch before a line of code: it proposed penalising leap size and register drift, but the
generated bass already matched Bach's register (median 50.9 vs 54.5) and leapt far too
LITTLE (a sixth or more 8.2% vs 22.1%, mean interval 3.11 vs 5.53 st). "Sink then leap
back" is not a population trait either (recovery 11.3% vs Bach's 35.9%) -- bourree C/2003
bars 15-16 is a local event, not the statistic. The one defect the corpus supported was
the re-strike: 65.0% of bars against Bach's 24.6%.

The design demoted a candidate equal to the previous bass to last place in
_gait_bass_candidates. Predictions P1-P6 written first; the fixture prediction ([G1, C2,
C3]) held and the targeted tests passed 20/20. The 30-seed re-measurement then REFUTED it:
P3 failed (line median fell 6.3 semitones to 44.6) and P6 failed (the across-bar re-strike,
which already MATCHED Bach at 8.2%, went to 0.0% against his 9.9%).

Root: the key compares PITCH, and the candidate set holds the same chord tone at every
octave, so the cheapest way not to repeat is the same note an octave away. Pairs at exactly
+/-12 semitones are now 35.6% of all motion against Bach's 8.9%. The bass did not stop
hammering one note -- it hammers it in alternating octaves, with the mean leap nearly
doubled and parallel perfects tripled. Reverted, not committed; the diff is kept beside the
measurement and the finding carries the diagnosis and a DO-NOT-RE-PROPOSE.

Also learned, and written into the finding: three of the six predictions were one-sided or
unfalsifiable. P2 asked for a floor with no ceiling, so a wild overshoot "met" it; P5
quantified over seeds that never re-strike, and all 30 do, so it tested nothing.

Bob's blind reads, both recorded and both landed on master. (1) The 20 countersubject
pairs: solved 11, constructed 9, reversing by mode (major solved 7-3, minor constructed
6-4), "none of the forty lines is distinguished"; one claim of his is recorded as WRONG
(he calls two minor pairs identical; four different subjects, four different md5s), and he
caught two defects in the demo BUILDER that weaken four of tomorrow's pairs. (2) The #0384
invention chord-quality A/B: he picked the PLAIN side twice, on TEXTURE not colour, while
granting the drawn side the better material -- which points at the episodes (5 of 22 and 10
of 22 episode bars differ) and not the harmony. Recorded as evidence; the ear gate is still
the operator's.

#0404 landed on master naming the prelude and toccata-prelude as the quality route's
consumers. Since f836b351 the imitative model is another, behind the #0384 opt-in, and the
same per-row table is wrong in OPPOSITE directions at the two grains -- bar-long sevenths
in the prelude, 5-10% of slots in the invention where MIN_SEVENTH_SPAN gates them. One
root, now written into both findings.
