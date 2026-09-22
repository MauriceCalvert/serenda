## 2026-09-22 (14:23) — #0404/#0415: the screen is built and works, and BOTH wirings are refuted by one cause

Took the operator's 2026-09-22 SCREEN AT THE DRAW ruling to code. The screen works and reaches its
target. Every way of wiring it into the draw is refuted, and the two failures have one cause.
Nothing reaches master but an L017 constant unification; the build is preserved at 237245a7a.

FIRST, A MEASUREMENT NOBODY HAD: the leap-bounded population SPLITS, and only one half is the
cell's. Six prelude seeds, upper voice against plan.harmonic_grid, the corpus's own classifier:
INSIDE one cell statement 106/172 = 0.616; at a statement SEAM 106/125 = 0.848. Bach is 0.944. So
the within-statement half is the defect and the seam half is nearly right -- and the seam notes are
bounded by the NEXT statement, which is the rotation's choice of opening chord tone, not a property
of the cell and not screenable at the draw. The cell screen reaches exactly the faulty half, which
is what makes the ruling the right instrument. With it live, within-statement goes 0.616 -> 0.919
and the seam half improves incidentally to 0.890.

THEN THE REFUTATION, AND IT IS ONE FACT. The screen has a DEGENERATE MAXIMISER: octave
displacement. A +/-7 diatonic leap returns to the SAME pitch class, so a cell built of octave
displacements keeps every leap-bounded note on whatever chord tone it anchored to -- it passes
trivially, always, over every chord -- while a genuine arpeggio fails on any passing tone it leaps
into. The screen rewards octave-snapping and punishes real arpeggiation, which is the opposite of
the intent.

Both wirings are that fact in different clothes:

(a) Folded into the `seats` callable: `piece_currency` and `piece_shape` draw from the FEASIBLE
sets, so the screen moves those distributions instead of choosing inside them. Eight fresh seeds:
arpeggio figures 5 of 8 -> 1 of 8, and the octave-snap (-7,7,-7) 0 of 8 -> 3 of 8 -- the cell
#0508 is named for and that blind Bob refused. Note counts fell ~38% on three of six seeds as the
drawn currency moved with the feasible set. It also defeats a mechanism built for exactly this:
piece_shape draws at the pool's own counts because he heard five pieces of one shape on 2026-09-16.

(b) Applied to the cell draw alone, leaving currency and shape on the unscreened seats: the
distributions are preserved and 5 of the same 8 seeds REFUSE, all on companion_admits -- "no
derivation of the head (7, 1, -7) is admissible as its companion". The heads the screen selects are
the octave-displacement ones. The same five compose clean at master. That lands inside #0508's live
ruling, so it is not this finding's to force.

WHAT IS OWED HIM, AND IT IS SMALL: should an OCTAVE count as a leap for this screen? Excluding it
dissolves both failures. The honest cost is that Bach's 0.944 was measured WITH octaves as leaps,
so the target must be re-measured excluding them before ours is judged against it.

LANDED: the leap/step cut is now named ONCE (constants_piece.LEAP_OR_STEP_SEMITONES, L017). It had
three copies -- the corpus decorator that BAKES it into tNoteDeco.leap_or_step, the probe that
compares Bach to us through it, and the screen. A screen classifying a candidate cell differently
from how the corpus classified Bach would be measuring nothing.

TWO INSTRUMENT FAULTS THIS COST, both nearly fatal to the conclusion:
1. The first predictor fed absolute pitch classes to harmony_scale.diatonic_pos_to_midi, which
takes OFFSETS, so its `pc < root_pc` octave branch fired wrongly and corrupted precisely the
semitone intervals the leap/step classifier reads. It reported the drawn cell at 0.000 against a
realised 0.789. The disagreement with the composed piece is what caught it.
2. A batch of single-seed composes reported 5 of 8 FAILED and they had not -- compose_run.py's
pool, the outstanding list's own entry. `--workers 1` composed every one. I was one step from
recording "the screen refuses 5 of 8" as a property of the screen. The real count is the same 5,
for an entirely different reason, and that distinction IS the finding.

SURFACED IN PASSING, AND IT IS BIGGER THAN THIS CHANGE: the prelude figure pool is 81% stale.
tests/prelude_cell_pool_test.py is red ON MASTER and is NOT one of the 14 registered deliberate
reds -- the count is 15. The live pool motion_preludes_cells.yaml has 37 cells stamped
2026-08-03; the slice vocabulary it was promoted from was re-mined against the rebuilt
canonical.db on 2026-09-21 and now holds 21 (it held 46 at promotion). 30 of the 37 pool cells are
rows of neither. Every prelude composed today draws its figure from a pool four fifths of which
the current mine does not produce. Re-promoting changes every prelude's figure and is ear-gated,
so it is carried in todo.md with its numbers, not fixed here.
