## 2026-09-20 (18:19) — R10 S4: the surface rules promoted, and compound melody gets the dial it needs

Operator, 2026-09-20, two rulings in one session: "draw the length its own architecture admits instead of
being handed one", then "the goal is compound melody, no more, no less" and "pin it at the conjunct end".
Both are built. Branch s/cello-soprano, four commits, all gated.

THE LENGTH RULING FALSIFIED A RULE OF ITS OWN S3.2. admissible_lengths returns the lengths at which an
architecture can be built at all; 60 of 91 in 30-120 bars, the set 42-101, with Bach's own 42, 63 and 88
all inside it. Drawing the length then dropped acceptance to 338/1000 -- LOWER than handing over five
hand-picked lengths, three of which were Bach's own and flattered the bands. The cause was a real
modelling error: the phase-length histogram pools thirty phases from pieces of 8, 10 and 12, so its mean
share is 0.099 -- a ten-phase piece. Draw twelve and the set sums to 1.19; normalising puts the longest
near 0.116 where the family's floor is 0.127. The count and the share distribution are NOT independent.
Drawing the phase set from the support its own band admits took it to 462/1000. That also answered the
question I had put to him about the longest-phase floor: the band was right, the draw was wrong.

S4's MEASUREMENT REPRODUCES S22 EXACTLY -- hold, the weave split with its octave spikes, the weave head,
the gap band. Three averaging disagreements are published side by side rather than resolved: move size
4.05 not 4.11 (S22.2's row had no source; size_semitones_when_moved was added to the strands mine so this
one does, +47 lines, 0 deletions, model test still green), the pedal multiplier 1.262 or 1.272 against
S22.4's 1.302 which is neither, and opens_window 0.436 over five or 0.466 over six. My first weave-cut
rule was "widest gap", which is an invention and silently disagreed with S22.3; every candidate cut is now
published with the grouping it produces and S22.3's is marked chosen.

THE FINDING THAT MATTERS, AND IT CAME FROM HIS GOAL. Compound melody's two halves were already on the
record -- blind Bob at S14: "compound melody needs registral AND metrical invariance". S14 built the
metrical one. The registral one is the top's CONJUNCTNESS, and S13.1 had already convicted the design on
it (Bach 1007 steps 0.463 of its bar lines, median move 1 semitone; seed 1000 stepped 0.220 and moved 4).
At the window grain it runs 0.112 (1010) to 0.521 (1007) -- 4.65x, the widest spread of any top quantity.
S22.7 CANNOT SET IT: its only top dial is hold, r = 0.692 (r-squared 0.48, against the 0.945 that
justified collapsing top hold into bass hold), and S22.7(4) correctly sends move SIZE to a pooled constant
(1.45x), which leaves nothing choosing step against leap. A generator built to S22.7 gives every piece the
family's AVERAGE conjunctness, and 1007 is as unreachable as 1010. So S22.7 has eight rule shapes now, not
seven, and FOUR per-piece scalars, not three.

PINNED, on his ruling, at 0.521 -- the family's own maximum, which is 1007's. The first pinned rule in
this layer: drawing it from the attested range would draw a prelude that is not a compound melody at all,
which is what "no more, no less" rules out. The mine measures and the grammar decides which measurement to
promote, so the pin is a promotion choice over a verbatim leaf, not an authored number.

`tie` IS BLOCKED and says so in the data. S22.8 calls the six-piece re-mine "the prerequisite"; census
rests on _HAND_ROOTS, a hand-read root grid for 1007/1008/1009 alone, so it is hand analysis on three more
preludes. Absent from the grammar, published in the mine with its evidence and its blocker.

NOT DONE, DELIBERATELY: replacing the five readers in the engine. They sit in the surface path S21
half-rewrote and S5 finishes -- the same path carrying six failing cell tests -- and changing both at once
in a coupled space is the whack-a-mole the method exists to prevent.

Gates: R7 promotion + piece-free valve + the form gate, 111 passed / 8 skipped; lawcheck --new-only clean
(the hook caught two L028 sites --new-only missed on untracked files: a pitch-class fold and a
compound-metre test, both now named and declared); validate 456.
