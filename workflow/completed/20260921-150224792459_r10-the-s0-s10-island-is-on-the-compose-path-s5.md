## 2026-09-21 (15:02) — R10: the S0-S10 island is on the compose path; S5's swap is built but not landing

Operator: "Wire the cello's S0-S10 island then build S5."

# WIRED. The FORM is the rules', 13 of 13 seeds compose.

`pinned_metre`, `journey_labels`, `body_bars` and `_plan` all answer from the rules now:
`solo_line_rules_draw.drawn_form(slice, seed)` draws a FORM ARCHETYPE and realises it (the length is
the sum of its phases, S9.3), `solo_line_synth.synthesized_plan` supplies the metre and the key
itinerary, and `solo_line_rules_plan` assembles regions, pedals, apex, close and devices. A model
file is read for the five SURFACE tables and nothing else, and is chosen by the piece's METRE --
those tables are counted per bar or per beat, so a half-bar figure window does not divide a 3/4 bar.

Thirteen seeds in C: 12 error-clean with no warnings, 1 with one warning, 0 refusals. Lengths 47-86
against Bach's 42-91; `spun` realises 45-68 and `sequential` 75-101.

S6.4 said wiring comes after S4 and S5; the instruction reverses that, and the cost is only that S3's
acceptance test still cannot run.

# FIVE FAULTS THE ISLAND'S OWN GATE COULD NOT SEE

1. Every pedal block stood on PITCH CLASS 0 -- a literal. The bass reads it as the pitch it stands
   on and the walk as the note the bar's triad must hold. In C major a hardcoded 0 reads as a
   perfectly good tonic pedal, which is why a C-major gate passed it. Blocks now stand on the tonic
   of the region they open in and the dominant block on the home dominant; asserted in A major.
2. The last block was always the dominant, so the close opened on a V pedal while the cadence
   arrives on I -- one bar narrowed to both, and EVERY seed of a tonic-closing form refused. S9.4's
   fourth rule was measured and never reduced; it is now mined as `closes_over` (read off the
   closing phase's own name) and promoted.
3. The closing block could cover the final bar, which `solo_line_bass.segments` refuses outright.
4. 5 of the first 13 seeds refused with "no walk honours every anchor and device from bar 1". A
   drawn device was seated across a bar the anchors had already pinned to one root. Fixed at source:
   `solo_line_walk_anchors.pinned_bars` is now one authority that both `_admitted` and
   `solo_line_devices._free` read. 5/13 -> 0/13.
5. `_ARCH` mapped the archetype's PEDAL phase kind onto the arch type `pedal_block`. Both model
   files refute that -- BWV 1007's `pedal_on_I` and `upper_reiterated_pedal_on_II` carry
   `home_stretch`, and the only span either file calls `pedal_block` is the home-dominant block. A
   pedal PHASE now takes its tonal role and the BLOCK is overlaid where it sits.

`ModelPlan.transpose` is deleted (S6.3): a synthesised plan has no source tonic, and the only reader
was a trace line that would have printed "+0 semitones" under every prelude. `phase_degrees` is
empty for a rules-built plan rather than guessed.

# S5: BUILT, ONE PROBE SEED IN THREE COMPOSES

And the first diagnosis was REFUTED by measurement, which is the part worth keeping. The claim was
that the rules-built register hands the cell path windows too narrow for the family's vocabulary --
0.214 of composed windows within five semitones of their bass. Asked of the family: BWV 1007 writes
0.107 of its own figure windows that tight and BWV 1009 writes 0.307. Ours sits BETWEEN them. The
register is not the fault and must not be re-proposed as one.

Three real classes, two fixed: a ONE-SEAT window that two rules jointly forbid (the exclusivity
exists to separate two strands and a one-seat window has one -- now exempt, as an apex bar is); the
`pedal_block` mis-labelling above; and, still open, the CLOSE's own pool -- three shapes, twelve of
its fourteen mined cells a single note -- asked in 3/4 to sound both anchors in one cell.

S21.9's first half is built and kept (`solo_line_cell_chain._steered`: the strands PREFERRED, never
required). It moves a refusal one window earlier and no further, so S21.9's second sentence is the
real mechanism and it is a change to the shape matrices, not to a filter.

# BOB, BLIND, ON A WIRED PIECE: NOT FIT TO AUDITION

Root, unprompted: "the piece has no unit above the single note... a process that picks each
semiquaver independently from the set of notes allowed by the current harmony and the current
register" -- which is the weave exactly, and #0513 arrived at independently on a different piece.
One NEW measured fault worth its own look: bars 19-52 of seed 1005 contain not one accidental. The
whole harmonic argument is over by bar 18, 20% of the piece.

# GATE

lawcheck clean, validate 485 findings OK, targeted suites green. `tests/solo_line_line_test.py`
carries SIX pre-existing reds (#0492 said four; brought current) -- confirmed not this session's by
running the file with this session's cell-path changes stashed and getting the same six.
