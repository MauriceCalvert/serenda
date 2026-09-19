## 2026-09-18 (20:24) — Bob on S3e: the arc is fixed, the strands need a clock

Blind Bob on the two error-clean seeds of S3e (1002 on the 1007 model, 1001 on the 1009 model), fed the
.note file and the rubric and nothing else. Both NOT FIT -- but the readings disagree about the arc and
agree about the strands, which is what makes them worth acting on.

THE ARC IS FIXED, and he says so unprompted where his rubric forbids unearned praise: seed 1002 "it
genuinely goes somewhere over the whole span ... That arch is audible and it is the only structural thing
in the piece that works." The same reader called the same model "corrugation, not an arch" at S4d. Bob's
fault 1 of S12.1 is closed.

COMPOUND MELODY IS HALF BUILT, and both readings name the missing half identically without being asked.
1002: "One line. Not two strands, and this is not close ... these low notes recur at no consistent pitch,
on no consistent beat, and at no consistent interval ... The ear cannot hold a bass it cannot predict."
1001 states the principle: "Compound melody needs registral AND metrical invariance; only the first is
here ... A pedal the listener cannot predict is not a pedal -- the ear re-folds it into the one line."
That is exactly the split: S3e gave both anchors a planned PITCH and the gate proves every bar sounds
both; where in the bar they are struck is drawn by nothing. S8.13 deferred it in its own words ("Where in
the bar the anchor is struck and how often ... the line's, S4") and S4 never built it. Measured on 1002:
the bar's lowest note falls on beat 1 in 0.405 of bars over 12 distinct pitches across 19 semitones,
against Bach's 0.449-0.720 and a role law seating his bass on D3/G2/A3. The facts are in strands.yaml
(first_strike_slot, first_strike_metric_level_in_bar, strikes_per_bar) and no code reads them. THE CLOCK
IS THE NEXT WORK, on the evidence of two independent blind readings.

ONE REGRESSION BOB FOUND AND I FIXED. S4a bounded every bar by apex_midi - (0 if it holds the apex else
1), so no free bar could reach the piece's highest note; replacing that constant with a drawn roof dropped
the guarantee silently, because the apex pitch sits inside the family's own top band. BWV 1009 places its
apex at bar 48 and a free roof reached it at bar 6, after which the ceiling was touched in 9 of 88 bars --
Bob: "it never goes higher ... the same gesture eight times, not an intensification." Holding every
non-apex bar strictly below the apex seat restores it: 1 of 88 bars, and that bar is 48. The 1007 model is
unchanged (3 of 42, its own apex bars), which is why it was invisible on the model S3e was measured
against. Gate re-run after the fix: 63 pass, the same 2 red, no new failure; error counts unchanged.

His remaining faults are all stages this ruling never touched: no close on both (S6), literal half-bar
repetition at 1002's bars 21/24/31/34 (S5 and the drawn habit), static single-harmony bars, and the
unreturned register tear at 1002 bar 41 -- which is the apex bars' exemption from the gap band, the one
place S3e made the register wider rather than narrower.
