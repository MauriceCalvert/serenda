## 2026-09-22 (14:52) — The octave ruling is discharged; the screen's QUANTIFIER is the defect, not its criterion

Took the operator's octave ruling to code. Both halves of it are done, and the re-measurement
DISCHARGES the risk he named: the target does not move.

BACH, RE-MEASURED THE SAME NEW WAY. `preludes` slice, 96 movements, leap->leap chord tones:
counting octaves as leaps 15662/16585 = 0.944; OCTAVE-BLIND 14160/15021 = 0.943. Only 1564 of
16585 leap-bounded notes involved an octave and they were chord tones at the same rate. The
comparison stays like for like, and `probe_skip_chordtone.py --bach` now prints BOTH readings so
it cannot drift again.

THE SCREEN REBUILT OCTAVE-BLIND STILL FAILS, AND NOT BECAUSE OF THE OCTAVE. 5 of 8 seeds still
refuse. Measured per cell against three refusing seeds' real grids: on `prelude C/11`, 42 spun
chord windows, 15 cells past metre+interest -- the cells that PASS are (-7,7,-7), (7,1,-7),
(7,-7,7), (-1,-1,-1), (3,-1), all with ZERO windows lacking a clean anchor, because octave-blind
their leap-bounded set is EMPTY and they pass VACUOUSLY. The cells REJECTED include every genuine
arpeggio, and (2,3,-5,2,3) is thrown out for failing ONE WINDOW IN FORTY-TWO. Seed 16 the same
shape (5 of 34), seed 13 the same ((5,-2) on 1 of 23).

SO THE QUANTIFIER IS THE DEFECT, NOT THE CRITERION. "Every chord must have a clean anchor" demands
42/42 where Bach is 0.943, and an all-or-nothing filter over a whole piece necessarily selects for
the cells with the fewest judged notes. Octave-blindness removed the REWARD for octave snapping
and left the VACUOUS PASS untouched -- which is why the same 5 seeds failed both times, for what
looked like the same reason and was not.

WHAT THE MEASUREMENT SAYS THE RIGHT GRANULARITY IS. The decision is per STATEMENT, not per piece.
`rotation_anchors` already chooses which chord tone each statement opens on, freely, among chord
tones. For (2,3,-5,2,3) on seed 11 a clean anchor exists on 41 of 42 chords -- preferring one
where it exists would state the chord 41 times and not on the 42nd, which is what 0.943 looks
like. `spun_seat.clean_anchors` (built, at 237245a7a) is exactly the function such a preference
needs, and preferring among anchors is not bending a cell: it chooses among chord tones the
rotation was already free to choose, so it is not the 2026-07-13 route. But it MOVES the mechanism
from the cell draw to the anchor rotation, which is a departure from "screen at the DRAW", so it
is his.

LANDED: the probe reports both readings and carries `returns_same_pitch_class`. And it had a LIVE
NameError on master -- the previous commit's L017 rewrite replaced the constant's definition
without inserting its import, because that one string replacement was not asserted while the
others were. The tool raised on import. Every edit in that patch script now asserts its own match;
an unasserted replace that silently does nothing is indistinguishable from one that worked.

NOT LANDED: the screen, in either form. 237245a7a holds the first; the octave-blind version is not
committed because what refutes it is the quantifier, not the octave rule it implements.
