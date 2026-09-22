## 2026-09-22 (10:05) — #0526: the pile's stretto follower was cut because only the episode could yield

Built `EntrySpec.start_offset`, the symmetric partner #0500 named and did not build, and closed
#0526 with it.

THE DEFECT. A delayed entry's follower opens `delay` in and still owes the whole subject, so the
entry needs time past its claimed bars. #0500 called that `overhang` and gave the following
EPISODE a `start_offset` to yield with -- but gave the ENTRY none. So where the next bar was owned
by another stamp the planner had no way to say "the next entry is entered late" and denied the
overhang outright, cutting the follower. The denial was correct; the vocabulary was incomplete.

THE POPULATION, which the todo.md entry never had. Eight duetti, `G/1000-1003` and `G/1005-1008`.
Six carry a denial, seven denials in all, worst `G/1002` at 2 of 7 notes -- the exact severity of
#0500's own original repro. And the neighbour is not "another stamp" in general: it is the
exhibition's PILE, 6 of 6, `arrival`/`pile`/`trade` in three consecutive bars with the mirror
stretto always on the pile bar. Never a cadence, never the recap. That is what made route 1 viable
-- a cadence could not have been moved at all.

THE BUILD. `stretto_tail.slide_chain_admissible` walks forward in `entry_bars` steps through the
development's own cause bars to the first free bar, where the episode absorbs the residue as it
has since #0500, and refuses the whole chain at its SOURCE if the walk meets a cadence, the recap
or an exposition entry -- a slid entry cannot give the time back, and trading a cut stretto
follower for a cut plain statement is the worse of the two. Bar arithmetic only, so it is
answerable before any entry of the chain is built. A slid entry SLIDES entire and owes its slide
back as overhang; the renderers take the slid start and keep the end measured from the CLAIMED
bar, so `overhang` keeps its single definition.

RESULT. 7 denials -> 0, 6 affected pieces -> 0, all eight still error-clean, checker warnings 40
-> 40. `G/1003` and `G/1005`, the two pieces that never had a denial, are BYTE-IDENTICAL.
invention/prelude/sinfonia at C/1000 all error-clean.

THE EAR, and the thing worth keeping. Blind Bob refused all three after-pieces -- and refused the
BASELINES too, for wholesale bar repetition, bars that tremble in place, register plunges and a
cadence that does not arrive, every one of them separately tracked. Fault-scoped, none of it is
this. What released it is that Bob, blind and unprompted, named THIS defect in the baselines with
the attest's own numbers: `G/1007` *"Bar 23, beat 2.5 ... it stops dead after five notes"* against
the attest's `follower 5/8`, and `G/1002` *"Bar 26 is a hole. The lower voice has exactly two
notes in it"* against `follower 2/7`. In the after reads the complaint is absent from both. That
also settles what #0500 could not: its release came on `G/1005`, one of the only two clean pieces.

METHOD NOTE WORTH MORE THAN THE FIX. Running Bob on the BASELINE is what decided this. Three
after-reads alone would have left a refusal with a new fault at the change's own site and no way
to weigh it; the baseline read turned that into a measured trade. When a change repairs something
and the gate refuses anyway, read the before-state with the same instrument before concluding
anything.

ONE COST, NOT THIS FINDING'S. `G/1007` gained a parallel unison at bar 23 beat 4, which Bob named.
It is the mirror stretto's own leader-against-follower vertical: the FIRST of the two unisons is
byte-identical at master, and the second exists only because the follower is no longer cut.
Revealed, not caused. Unreachable by the seat search -- the voices coincide in PITCH CLASS, so
every octave reseating gives a unison or an octave and `parallel_perfect` fires either way, and
the search already ranks warnings second and already sees the complete follower. The defect is in
what the certifier admitted at 3/8, which no rendering could contradict while the follower's tail
never sounded. On the outstanding list in `todo.md`, not filed.

FIXED IN PASSING. `stretto_tail.py` named `planner.entry_planner_sequence.grant_overhangs` as the
decider of the overhang question. No such function has ever existed.
