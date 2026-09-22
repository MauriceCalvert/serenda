## 2026-09-22 (12:24) — All five operator decisions taken and recorded; the queue is 11 ready / 0 awaiting

Walked the operator through the five open decisions one at a time, with what each answer costs. He
answered all five on the first pass. The queue went 3 ready / 8 awaiting operator -> 11 ready / 0
awaiting. assignee: operator is now 0 across 490 findings.

1. #0404 + #0415 -- SCREEN AT THE DRAW. A drawn GestureCell is screened against the chord it will
be spun over and never bent; one that does not fit is rejected and another drawn. In
composition_model/device_schedule_cells, never realizer.spun_* (both findings measured that
nothing there reaches it). He took the screen over the re-fit because the re-fit pays the
2026-07-13 cost it was set aside for -- snapping a fast spun cell flattened the subject and
collided adjacent notes into a stutter -- while the screen avoids it by construction, and because
#0404's own measurement is admission-shaped: Bach's leap-bounded notes are chord tones 0.944
against our 0.678. Accepted cost: a smaller pool. If it empties, THROW (L021); an unscreened
fallback would reinstate the defect exactly where the pool is tightest.

2. #0508 -- THE SPLIT IS BLESSED. Half two stays on master, s/f0507-metre stays DO NOT MERGE.
Separability was proved not asserted, half two measures 18/20 against 17/20, and half one is
broken (a literal_repeat ERROR, and it misses the intent on the ruling's own example). The
blessing is of HOW THE WORK LANDED, not of its commit's claim -- the finding stays open, the
contour axis is closed by construction, and the live axis is the RHYTHM.

3. #0491 -- S4e's REFERENCE POPULATION IS THE WRONG ONE. Re-derive its band under the no-adjacency
constraint the generator obeys; the repeat-run law stands. He ruled it a re-measurement rather than
a widening on the evidence that Bach writes a stopped three-run 0 of 2283 onsets -- categorical,
not a rate, so the constraint is real music. Derive ONCE and keep what it yields; do not tune until
[1007-C] passes, and edit no test.

4. #0411 -- L010 IS AMENDED, and this is a Tier1 change. A minor key area's dominant carries its
leading tone whether or not it resolves down a fifth; the "sequence-interior minor v ... stays
natural" clause is struck from laws.md and from harmonic_grid.md's reading of it, in the same
commit. Decisive for him: it is a CONSTANT, not a draw -- the constant beat every conditional
tested, 95/126 against 93/126 -- so draw_quality is not needed and HULL_MIN_POPULATION's 16
against the sinfonia slice's 15 no longer blocks anything. The second parked question dissolved
with the first. Accepted cost: a 24-point overshoot of Bach's minor rate, the same overshoot
already accepted in major, taking a 100-point mode asymmetry to none.

5. THE REGISTER ROOT -- RE-VOICE THE FIGURE'S ANCHOR. Stop hard-anchoring the figure to the chord
ROOT; anchor on root/third/fifth (S4.3's bass-function line, S6). He took the option the design's
own S2 already names rather than reversing S13.7/S13.14, and S2 is the argument: our median
per-bar register move stays 5.00 st against Bach's 2.46 EVEN UNDER THE GLOBAL OCTAVE OPTIMUM,
because 5 semitones is the falling-fifths root motion and our figure is hard-anchored to the root.
No octave chain reaches 2.46. S13.7/S13.14 are NOT reversed -- the figure keeps its ear-tuned
register and the DP still does not get the figure thread. Scope is the first thing a build session
settles, with a measurement: S4.3's line is written as a LOW-voice mechanism, and if extending it
to the figure cannot be done without giving the DP the figure, STOP -- that is the option he did
not take.

WHAT WAS WRITTEN: each ruling into its own finding; L010 in laws.md and its reading in
harmonic_grid.md; the handoff's stopping condition replaced (it still told the next session the
register-authority question was owed) and its now-empty "Decisions that are the OPERATOR's"
section retired.

WHAT IS STILL BLOCKED, AND IS NOT A DECISION: #0496's axis 3 on W6's diatonic matcher -- our side
of the rate is measurable and Bach's is not, and half a comparison is not an answer; and #0507's
route 3, which the owed Bob read redirected away from the cell pool toward the top line's absent
contour.

OBSERVATION WORTH KEEPING: every one of the five was answered immediately once it was stated as a
single sentence with the cost of each answer attached. The expensive part was deriving the fork --
three of the five had a prior ruling that had been taken to code and refuted, and that history is
what made the question answerable.
