## 2026-09-20 (16:09) — R10 S2: the form synthesises, and ModelPlan turns out not to be buildable yet

R10 stage S2 is BUILT and GATED, nothing is wired, and the build produced a structural finding that
re-orders the rest. Branch s/cello-soprano, UNCOMMITTED, on top of S0+S1 from earlier today.

S2 DOES NOT RETURN A ModelPlan, AND THAT IS THE FINDING. S6.2 said the swap was "a new builder
returning the same aggregate". It is not: of ModelPlan's fifteen fields the form rules supply six
outright and two partly, and SEVEN have no piece-free source at all -- the five per-piece surface
tables (bass, top, clock, figure, weave), `devices`, and `phase_degrees` (whose walk_degrees.yaml is
one of the eight files still keyed by named piece). Inventing them would be the authored constant
this whole document exists to remove. So S2 delivers SynthPlan, which is what S6.1 always named, and
S3's acceptance test -- delete data/models/cello_prelude/ and a prelude still composes -- CANNOT pass
before S4 and S5. Nor may the three hooks be re-pointed one at a time: solo_line_plan:95-99 asserts
the brief's key path and metre ARE the drawn model's, so a synthesised metre reaching pinned_metre
while model_plan still reads a file makes every compose refuse. Wiring is ONE atomic step, after
S4/S5. Written up as S6.4.

WHAT IS BUILT. solo_line_form_rules reads the four promoted files into FormRules; solo_line_synth's
synthesized_plan(slice, seed, mode) is pure and lru-memoized on exactly that triple;
solo_line_synth_draw draws what the LENGTH constrains; solo_line_synth_spans tiles the bars;
solo_line_synth_bands judges the result against every band. Four new domain modules, all re-exported
through the common.domain facade. Measured directly: 19-51 statements each, well under M008's 80.

THE SPLIT BETWEEN THE TWO HALVES WAS SETTLED BY MEASUREMENT, NOT TASTE. Drawing everything in the
triple-pure half accepted 167 of 1000 recombinations. The rejections were not the family being
strict, they were the draw being blind: bars_per_phase ties the phase count to the length so tightly
that 42 bars admit exactly ONE of the five attested counts and 88 admit three, so drawing against the
open band 8-12 and testing afterwards discards four fifths of the seeds to learn something arithmetic
already knew. Moving the count, the close, the departure and the return to where the length is visible
took it to 376. Replacing S3.2's "put the residue on the longest phase" with largest-remainder
apportionment took it to 407 -- the old rule pushed the longest phase outside the family's own
0.127-0.193 in one draw in six, because with 8-12 phases and a three-bar floor the residue is several
bars, not one. S3.2 is corrected in the same commit.

MY OWN BUG, CAUGHT BY THE FIRST SWEEP AND WORTH RECORDING. The top failure at 17% was "a pedal block
runs past the piece", 143 of 833: I had assigned the long block to the first dominant block, which is
usually the LAST block, and 0.193 of a piece cannot start at 0.86 of it. In the family the long block
is 1009's MIDDLE one at 0.5. The rule is geometric, not a preference, and it is now stated as such.

407 OF 1000 IS R4's EVIDENCE OBJECTION MADE QUANTITATIVE, and it is in the gate so that a change which
quietly halves it fails a test. The largest single remaining rejection is the FLOOR of the
longest-phase band (0.127) -- a floor on a maximum over n = 3, about 5% of all draws, and the one band
here I would not defend without his ear. THE LENGTH IS THE OPEN QUESTION: S3.3 offers two answers
(genre_length.yaml / the caller's scale) and a third became visible here -- the Form owns body_bars,
so it could draw the length its own architecture ADMITS rather than being handed one and rejecting,
which would take acceptance close to 1. His call.

S0's mine grew four leaves S2 needed and S0 had not published, each promoted: the region degrees per
MODE (no Weber or key-signature metric exists in src/, so the vocabulary the distance ceilings force
is promoted directly), the away-region length band (the last quantity in the region tiling that would
otherwise have been invented), the long block's fraction, and the dominant block's ordinary band
(4-17 is not a band to draw from -- the observations are 4, 4, 5 and 17, so uniform draws would make
ten-bar dominant pedals ordinary when the family has none).

GATE. tests/solo_line_synth_test.py 12 checks, all green: the same triple always answers the same
OBJECT, seed and mode each reach the draw, the tiling is deterministic in (plan, bars) so plan_spine
and build_spans cannot disagree, the tiled regions ARE the itinerary the resolver was handed, every
draw stays inside the attested metre / window / degree vocabulary, the window is as common as the
family makes it, every tiled form obeys the five laws re-measured on realised bars, the mine's own
fraction convention is pinned against Bach's three placements, and three refusals fire by name.
lawcheck --new-only clean, validate 456.

NOT GREEN, AND NOT MINE: six pre-existing failures in tests/solo_line_line_test.py (cell opening,
leap landing, tiling, no_line_joins), all reading load_cell_grammar. S21 replaced the cell surface
with the weave earlier today and left the cell path superseded but still gated; S5 -- "restore the
pooled surface, re-point the Form at the cell grammar" -- is the step that resolves them. Every src/
file this session touched is new except four import lines in domain.py, which are dataclass
re-exports with no side effects.
