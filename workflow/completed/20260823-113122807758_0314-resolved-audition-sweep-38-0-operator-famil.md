## 2026-08-23 (11:31) — #0314 RESOLVED: audition sweep 38 -> 0 (operator family-3 ruling landed)

The operator returned, cleared the overnight /goal, and ruled option A on the last fault (family-3
masked_resolution): free-tail scope. Applied @e047e141.

`_check_masked_resolutions(free_tail_spans=)` skips a leap-resolution whose resolving note is inside an
episode's directed free-tail span -- masked stays a hard ERROR everywhere else, DCP gate untouched. D012
warrant (a Fux-strict rule must not apply uniformly; a directed 2-voice run sheds its leading tone by
leap idiomatically), corpus (Bach ~4.7 masked/movement), and a trigger-specific blind ear read ("sounds
right"). E010 reserved the tier decision to the operator; I had drafted-but-not-applied it until he ruled.

RESULT: `invention --home-key C --seed {1000..1004} --bars 30 --tempo 80 --subject prize_Cm_45_45` =
0/0/0/0/0 errors. The audition sweep is CLEAN. Session arc 38 -> 0. Zero regressions 1005-1013; static
seeds byte-identical; 106 checker tests + lawcheck + M008 clean. Finding 0314 -> implemented.

Branch s/0318-voice-crossing is ready for the operator's ear + ff. Two taste forks remain for his audit
(not faults): bars 22-24 contour (rising sweep vs descending arc); #0318 exposition-answer exemption.
