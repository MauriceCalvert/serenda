## 2026-09-19 (20:05) — S2b: the episodes differ, the transform 2-cycle is gone, and the pastes are proved to be the register's

Session S2b of the algorithmic-fingerprints campaign: the two defects blind Bob raised against
W1/W2, plus a third he could not see that the checker had.

**Defect 1 -- the episodes do not differ. ROOT: the walked device is a CONSTANT, not a condition.**
Most gaps in a development are LINKS and every link carries the same device, so `preference_for`
handed every one of them `_HEAD_FIRST` and every one spun the kopfmotiv -- invention C/1000 used
three zones across seven episodes, G/1000 used ONE across eight. What differs gap by gap is the two
SEAMS, the statement the episode answers and the statement it delivers, and both are audible.
`preference_for(*, device, seams: GapSeams)` now reads them in four ordered rules: an inversion
TOUCHED on either side keeps the inverted material (W1 had the backward half only, and the forward
half is exactly what separated bars 11-12 from bars 19-20); a gap DRIVING INTO a key arrival spins
out on the fortspinnung; a gap DEPARTING one, and a two-voice panel, settle on the kadenz; anything
else answers the head with the head. No index is read anywhere -- the retired rotation was not
restored. Predicted zone by zone before the compose and confirmed exactly.

**Defect 2 -- two entries seat identically. ROOT: the seat search has no memory.**
`_search_anchor_grid` returns the first of 36 delay x lead-drop x CS-anchor candidates that renders
perfectly, and that candidate does not depend on the bar. New `planner.entry_seat_ledger`: the seat
identity is everything that fixes the rendered pitches, and it is the LAST term of the grid's key
and a condition of the early return -- a generator, not a guard (D010), and never at the price of a
fault (L021). The CAUSE mapping the S2 note suggested was rejected: a cause is not audible as an
interval and no measurement maps causes to spacings.

**Defect 3 -- S2 attributed G/1000's two `literal_repeat` errors to defect 1. WRONG.**
`select_transform` rule 2 was "never the same transform as the previous one", and over rule 7's
static weight ranking that IS a 2-cycle: bars 31-32 ran diminish_two / diminish_one four times over
under constant figures. A zone change alters the CELL and leaves the PERIOD. Rule 2 is now a ledger
over the admissible set -- and it had to move AFTER the augment gate and the tension preference,
because a ledger over the raw set exhausts into the scope-gated augments and lands on the
"original" fallback (found at the first run, corrected before the gate). Period 2 -> 4.

**Matrix (invention C/G/Am/Dm x 1000-1002): error-clean 9 of 12, 0 hard aborts, and the three
faulty cells are master's three at master's counts. S2's one regression (G/1000, 2 errors) is
gone.** Duetto G/1 byte-identical in its faults; sinfonia C/1000 unchanged. 2008 targeted tests
green, lawcheck --new-only clean, validate 454.

**Nine PRE-EXISTING test failures surfaced and drained, all test-stale:** four pinned the
composition grid as the literal 1/16 after `LEGAL_GRID` became 1/32 and now read the constant; six
pinned a refusal message that no longer exists, one of whose cases ("") is not a traversal but the
ABSENCE of a source and now has its own must-not-reject check; one pinned minuet seed 42, whose
final cadence is drawn per seed (#0346) and now draws an IAC signing no ornament, so the render
contract had nothing to sound.

**BOB, blind, on the same cell: STILL NOT FIT.** He RETRACTS defect 1 by name -- *"Neighbouring
episodes are not the same thought at a different pitch. Credit where it is due"* -- having tested
every episode bar against every other for transposed repetition. He does NOT retract defect 2: the
ledger moved bars 17-18 off bars 3-4, but bars 28-29 are still bars 9-10, bar 18's bass is bar 4's,
and bars 32-33 are bars 1-2's upper voice under bars 5-6's bass.

**And that non-retraction is the session's most useful result, because it is now measured.** The
ledger logs a warning when it cannot move a seat, and at bar 28 it says exactly one of the 36 seats
renders cleanly. Bob's own root cause agrees: *"Invertible counterpoint means the lines may swap;
it does not mean a line may be reused at an unrelated transposition without checking what it now
sits against"* -- the bar 5-6 bass sat a tenth under a subject at G5 and runs 1-4 semitones from
one at G4. **Every surviving paste is a place where the register left nothing to choose between.
That is #0466 / W5, and the finding now carries the bar-by-bar witness.** The seat ledger was
necessary and is not sufficient; no amount of choosing closes defect 2 before the register
authority lands.

Bob also refuses the episodes on a NEW ground that is not the material: they all weigh the same,
10-12 semiquaver attacks a bar, entries and episodes alike -- *"differing in figure while identical
in density, register span and articulation is surface variety, not real variety"*, with bars 23-26
(5-6 attacks a bar) as his counter-example and the best passage in the piece. That is W6's.

#0489 filed: the tonal answer mutates the head's first INTERVAL, so the subject opens on a step and
its answer on a leap spanning a tritone -- Bob's second-oldest unanswered complaint, said twice on
the same cell without being told. #0472's "Further sighting" table corrected: it was read off an
intermediate build and its rate claim must not be quoted.

**A ruling is owed.** Bob's loudest fault this round is that the piece never breathes -- no rest
over a semiquaver and no interior arrival in 37 bars. That is D017, a LAW, not a bug: the imitative
genres are continuous-flow, interior cadences light and elided or absent. He is blind to it and
argues against it. Is a two-part invention a continuous genre, or does it want joints?

THE EAR IS STILL NOT TO BE ASKED. Uncommitted on `s/fingerprints-s2`, which is also still owed its
ff into master (`d757106f`, one commit ahead, clean ff available).
