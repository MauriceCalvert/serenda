## 2026-09-20 (14:56) — R10: the cello prelude's rules layer -- study, rules, compose, with a one-way valve

Operator, 2026-09-20: "study bach's cello preludes... write that out as a set of rules/guides... totally
ignoring what we studied in 1, draw from 2 to get the shapes to write our prelude." Call it R10. Design
written: docs/Tier3_Design/cello_prelude_rules_layer.md, with cello_prelude.md S22 (the pooling
settlement) and cello_prelude_phrasing.md (M5) as its two measurement halves. Branch s/cello-soprano,
UNCOMMITTED. Nothing built.

R10 is A003 ("rules are data") applied to the one genre that does not obey it, and it retires R4 for the
SECOND time -- R9 retired it 2026-09-18 and was never built.

THE AUDIT. 29 MODEL read-sites against 3 GRAMMAR. The named Bach piece is not a bias in the composer, it
is the composer's spine: one randrange over data/models/cello_prelude/ supplies bar count, metre, phases,
itinerary, pedals, apex, close, figure window, clock, the soprano tables and the whole weave. It is wired
ABOVE the Form too -- brief_resolver:234 and brief_resolver_journey:103 both call drawn_model, and
solo_line_plan:95-99 ASSERTS the brief's key path and metre ARE the model's.

AND I MADE IT WORSE THE SAME DAY. S21 replaced a pooled surface grammar with per-slot tables measured on
one piece; line_cells/line_moves/line_realise/line_habits/line_seam are now read by NOTHING, and
solo_line.py still imports load_cell_grammar and load_seams without calling them.

THE FORM RULES ARE NOW COMPUTED (they never had been -- arc.yaml holds a six-piece census and nobody had
reduced it). INVARIANTS: exactly 3 pedal blocks (3/3); the close's first bar IS the third block's first
bar (3/3); the apex sits inside a home-dominant pedal block (3/3, 5/6); apex = MIDI 67 in G major, D minor
AND C major -- the ceiling is the instrument's, not the key's; the final sonority spans exactly 24
semitones, bottom pc = top pc = tonic. BANDS: first departure bars 5-8 whatever the length (spread 0.016,
the tightest quantity); home share 0.65-0.82; close 5-8 bars; regions 4 or 6 with signature distance <= 1.
DOES NOT BAND: apex fraction (0.534/0.683/0.905 -- the pedal-block law replaces it), bar count, phase
order, metre.

THE FIVE "UNPOOLABLE" TABLES COLLAPSE. They are not five tables: r(top hold, bass hold) = +0.945 over six
preludes, r(bass hold, clock.restated) = +0.783 -- top.window_motion.same and clock.restated are the same
quantity twice. The clock is POOLABLE once read per BEAT (the per-bar histogram was encoding 4/4-vs-3/4 as
a habit). Net: 3 per-piece scalars (hold, weave_mode, tie) + 4 family constants. The control that proves
the weave interior is genuinely per-piece: 1007 and 1010, same metre, same window, same grain, disagree by
0.29 and 0.39.

PHRASING: mineable as GROUPING, never as ARTICULATION. velocity is 127 in every note of all six;
release_tick is a flat 0.95 scaling, so a gate-derived "breath" fires wherever the note is long -- exactly
where a phrase ends -- and would confirm any breath hypothesis BY CONSTRUCTION (the S18.9 trap, caught
before building). Four silences in 193 bars.

THE HARD CONSTRAINT ON THE BUILD: the architecture is derived FIVE times (twice above the Form, three
times inside) and they agree only because drawn_model is pure in (slice, seed, mode). Any synthesis must
be pure and memoized on exactly that triple -- the resolve-time hooks cannot see the key, compass or
tempo. Blast radius is small: ModelPlan is read nowhere outside composition_model/ and common/.

ACCEPTANCE TEST: delete data/models/cello_prelude/ and a prelude still composes. Today it cannot start.

Build order S0-S6 with gates in the design. validate 456.
