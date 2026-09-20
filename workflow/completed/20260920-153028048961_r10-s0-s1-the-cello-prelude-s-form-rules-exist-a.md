## 2026-09-20 (15:30) — R10 S0+S1: the cello prelude's form rules exist as data, and eight files still name a piece

R10's first two stages are BUILT (branch s/cello-soprano, UNCOMMITTED). The composer is untouched --
nothing reads these files yet; S2 is what wires them. No pipeline run, no audition: there is nothing
to hear until S3 cuts the model path.

S0 -- tools/mine_cello_prelude_form.py -> data/mined/cello_preludes/form.yaml. A REDUCTION, not a
mine: it never opens the corpus (A007 -- arc.yaml is the reader) and asserts its two inputs carry one
corpus stamp. Two populations named and never mixed: SPEC = R1's three, FAMILY = all six, and every
law is reported at both. Section 3 of the design re-derived line for line, with the prediction
written down first and the run used to confirm it.

TWO DEFINITIONS HAD TO BE RECOVERED before the numbers would reproduce, and both were mine, not the
doc's. Home share is arc.yaml's own published leaf (0.81 / 0.667 / 0.761); re-deriving it by summing
region length_bars gives 0.656 / 0.731 because a region can open mid-bar. The phase-length histogram
bins on CENTRES 0.0625..0.1875, not edges -- on edges the weights are 14/7/2/6/0/1, on centres they
are the published 9/8/5/7/0/1.

ONE MEASUREMENT CHANGED THE DESIGN. Six of S3.2's bands were written rounded to two decimals, and
rounding to the NEAREST hundredth produces a band that EXCLUDES an observation: the first pedal
block's 0.302 is outside a 0.30 ceiling and the third block's 0.857 outside a 0.86 floor. All bands
are now the observed extremes verbatim -- final return 0.286-0.413 (was 0.28-0.42), home share
0.667-0.810 (was 0.65-0.82), placements 0.0-0.302 / 0.357-0.667 / 0.857-0.921, bars per phase to
10.111. The home-dominant pedal's band is now over EVERY spec block (four of them; 1008 carries two),
not one per piece -- placing a second block from a per-piece band would put it where none was heard.

THE GATE IS 23 CHECKS, SEVEN OF THEM REJECTIONS. The whole document re-derives (build() re-run and
compared leaf for leaf, which catches a hand-edit, a re-mine moving a number under an unchanged key,
and a reduction never regenerated); every law holds across the whole spec and accounts for all six
parts; every band contains its own observations and sits inside the family's. Then a raised apex, a
shortened pedal, a moved close, an itinerary ending on V, a narrowed final chord, an apex moved off
the pedal and an opening name reused mid-piece each break exactly one law and leave the rest standing
-- the falsifiable half a law owes.

S1 -- promoted to data/grammars/cello_prelude/form.yaml plus three M007 companions (form_arc,
form_phases, form_pedals). ONLY THE SPEC BAND IS PROMOTED. That was forced from two directions at
once: R1 makes the three the rule's population, and the existing R7 contract already requires every
entry to declare `preludes:` out of exactly those three -- a family-sourced rule could not have
stated its own population honestly. The R7 test walked all four unchanged, 65 checks.

THE VALVE, AND WHAT IT CANNOT YET CLOSE. A rule file may name no piece as a mapping key or inside a
`value`; `preludes:`, `source:` and a prose `note:` stay legal because the generator draws from
`value` and cannot read English. NINE of the seventeen files are clean -- the four new ones and
line_cells, line_moves, line_realise, walk_bass, walk_top. EIGHT ARE STILL KEYED BY NAMED PIECE
(line, line_habits, line_seam, style, style_open_strings, walk, walk_degrees, walk_free), so the rule
cannot be asserted over the directory yet. They are carried as a list that may only SHRINK: a new
file naming a piece fails because it is not listed, and a listed file that comes clean fails until it
is struck off. S4 and S5 clear them.

A CONTRADICTION IN THE DESIGN, RESOLVED. S2 banned "any absolute bar number" in a rule file and S3.2
then made the family's TIGHTEST quantity exactly one -- first departure in bars 5-8, whatever the
total. The real distinction is not absolute versus relative: it is whether a number means anything
outside ONE piece's numbering. Bar 37 is 1007's and is nothing in a 63-bar prelude; bars 5-8 from the
start holds at 42, 63 and 88. A bar COUNT is never a coordinate. S2 now says that, and flags
scale-freeness as a review-gate (E007) since no grep can judge it.

Targeted tests 107 passed / 8 skipped, lawcheck --new-only clean, validate 456. Next: S2, the
synthesis, whose hard constraint is purity in (slice, seed, mode) -- the architecture is derived five
times and they agree only because drawn_model is pure.
