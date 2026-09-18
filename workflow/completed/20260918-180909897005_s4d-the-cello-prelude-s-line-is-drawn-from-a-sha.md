## 2026-09-18 (18:09) — S4d: the cello prelude's line is drawn from a shape grammar, not from one model's tiles

Operator, on the S4a confirming compose: "is a good start but it is very close to plagiarism of
bwv1007. try to remain general". Two rulings followed. R8: the line draws a SHAPE and never a model's
tile. R9: the FORM is drawn from the family's bands, retiring R4. R8 is built and gated; R9 is not
started.

THE MEASUREMENT (M-J, tools/mine_cello_prelude_cells.py -> data/mined/cello_preludes/cells.yaml).
shape.yaml reads each prelude at its OWN figure unit -- 1007's half bar, the others' beat -- which is
why a 4/4 piece could only ever draw 1007's tiles. Re-tiled at the one grain all three share, the
notated beat: 598 cells, 65 shapes, 31 of them written by more than one prelude and covering 0.808 of
all cells. Nine of the ten (phase x bar position) cells are reached by all three preludes. The re-grain
is checked rather than assumed: 1008 and 1009 are already tiled there, and their cell counts, move
tables and seam censuses come back identical; eight cells read by eye agree 8 of 8.

The realisation grammar has almost no slack: a step token moves exactly one diatonic step (396 of 405
down, 304 of 313 up), a leap draws its size from one histogram and lands on a chord tone 0.83 down and
0.72 up. A fourth move appears that the half-bar reading hid -- the RETURN to the cell TWO BACK, which
is what 1007's ABAB alternation actually is, and all three preludes write it.

WHAT THE BUILD SETTLED, each by measuring: a shape's weight must be normalised to its own mass (else
one-note cells win and the line spins one note where Bach spins four); the opening table already
carries slot 0's chord-tone rate, so applying both counts it twice; a RE-FIT is the mine's own class
(one shape id, two realisations), and S4a's pitch-space version was a strict subset that offered almost
nothing; a note is weighed by what its PROFILE TOKEN lands on, not by its slot's marginal; a token's
diatonic sizes must be held to those that realise it (8 of Bach's step-downs move zero steps -- they
are chromatic inflections); and the exact repeat is a habit of a PIECE, not the family (0.02 / 0.06 /
0.26), so a composition draws one habit and keeps it.

A seventh, found by measuring after the gate passed: 44 of 25,800 adjacent pairs repeated a cell note
for note ACROSS A BAR LINE, which the family never does. The mine classes a pair by its output, so the
move label being legal did not make the output legal. The identical realisation is one path through the
cell and is now removed exactly -- off the seat, off its shape's share of the seat, and out of the
forward draw -- with no retry and no knob. Now 0 of 25,800, and the gate checks the pitches.

GATE: 63 checks, 200 draws per model, plus the move-share sweep over every habit against every model.
551 neighbouring tests pass, lawcheck clean. Five composes in C: seeds 1000, 1001, 1002 error- and
warning-clean, 1004 one warning, 1003 three literal_repeat (it drew 1009's repeating habit onto a 4/4
form -- the class section 2.13 measured on Bach's own 1009, so S5's).

BOB, blind, on 1000 and 1001: NOT fit, both. No register arc (the ceiling is a constant and the apex is
reached at bar 6 or stumbled into at bar 19, then plateaus); the repeated cell reads as a hiccup; no
close; register thrown about in 17-19 semitone leaps. CHAZ: the plan already carries the climb
(PlanApex.climb, climb_start_bar, climb_semitones, climb_bars) and nothing reads it but the trace line,
so S4b is UNWIRED rather than unbuilt; the close is S6; the big leaps are the seam census pooled over
the harmonic contexts, which carries 1009's pedal-block seams into bars that have no pedal.

The plagiarism is gone and it is checkable: S4a's seed 1000 opened with BWV 1007's own first tile
transposed, S4d's opens on none of his pitches, and the gate asserts that two seeds on one model and
key share no cell.
