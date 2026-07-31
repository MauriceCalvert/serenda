## 2026-08-01 (00:31) — Verified next steps recorded for the three least-obvious findings

Recorded the verified fix plans into the three findings whose next step was least obvious,
so the next session does not re-derive them. Analysis is the deliverable.

#0225 -- the two candidate anchors were weighed on evidence, as the finding asks, and
candidate 1 wins on a point neither candidate accounts for: the origin CANNOT be derived
later. The window boundary of a combined encoding exists only inside file_plan._windows and
is discarded; the numerator-1 anacrusis markers, the corpus's own best evidence of where a
pickup bar starts, are filtered out at plan_metre and never persisted. By the time
canonical_quantise._origin runs, everything that could distinguish 'the movement starts
here' from 'the first note sounds here' is gone -- MIN(onset_tick) is not a shortcut it took,
it is the only thing left to it. So the origin must be computed at LOAD and STORED on
tMovement, which makes it a schema change and a full rebuild. NOT ear-gated.

#0199 -- implement, not retire, with the trap written down: the obvious implementation keys
the floor off zone == 'fortspinnung', and FOUR non-subject callers use that same string
purely as an ordering mode. Keying on it would silently forbid 1- and 2-note gait,
ground-bass and countersubject rhythms. Thread an explicit min_notes instead; exactly two
call sites change.

#0207 -- splits into two pieces of very different character. Phase 1 (the measure_tension
loop, plus hoisting the four curve primitives that today live only inside chromatic/arc.py)
is purely additive, changes no note, is NOT ear-gated, and IS the acceptance gate this
finding names for itself. Landing it alone converts the finding from
falsifiable-but-inaudible -- the E007 trap it is filed under -- into a measured gap with a
number on it, which is what would tell the operator whether phase 2 worked. Phase 2 is the
ear-gated half.
