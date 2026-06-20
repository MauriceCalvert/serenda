# TODO

Loose work items without a single repro. Concrete defects go to
`workflow/findings/` (run `todo.cmd` at the repo root for the queue).

## Operator decisions needed

(none — all previously listed decisions were ruled 2026-06-11 and
live in v1_3_plan.md: D013 pair gate -> item 11 (option B, freeze
amendment signed off); criterion-2 gate -> item 10 (D012 severity
tiers, gate = zero ERRORS, pedal exemption amending R015).)

check_piece should DETECT a crossed minor 2nd (the lower-role voice a
semitone above the upper at a common offset), so composed PIECES are
guarded for it, not just subject generation. #0067 prevents it at the
subject-pair gate (`generate._crossed_minor_seconds`), but the piece
checker still misses it (D010: guards detect, generators prevent). No
current piece repro — file a finding if one surfaces in a composed
episode/entry; until then this is hardening.

#0066 watch item: when the ceiling-aware uncross (`episode_renderer.
_uncrossed_opening_knots`) declines a tessitura-breaching shift and accepts
the soft crossing, the re-pitched joint solve can expose a parallel-perfect
elsewhere on an already-marginal piece. Repro: the `invention`/Freude brief
at seed 18 (`output ... invention_G_18`) gains a parallel at bar ~16 (1 → 2
hard errors) while its range error is removed. Likely a [[0058]]-class
seam parallel surfaced by the register change, not the uncross logic
itself. Promote to a finding (or fold into #0058) if it recurs on a
shipping-corpus piece; the Full/{13,42,3331} corpus is unaffected.

Add Andante's full 28K diminution table to episode_solver.

Audit Andante's 30+ Viterbi cost terms (docs/Tier4_Specs/viterbi_specs.md)
against episode_solver's implemented set; port the terms that matter.
Follows from the 2026-06-10 episode-canon ruling (option A).

In prose for humans, write the project name "sérenda" (front-stressed,
SÉ-ren-da) so it does not read as rhyming with "surrender". Plain
"serenda" is the fallback for URLs, code, file paths, and identifiers
where the accent gets dropped.

## Humanisation layer (ported 2026-06-17; docs/Tier5_Guides/humanisation.md)

Build the validation corpus the design's §"Validation Strategy" calls
for: compare humanised output against transcribed performances (the Bach
samples in docs/Tier6_Reference/andante/viterbi/bachsamples/ are the raw
material). Until then the profiles are unvalidated hand-tuning.

Declarative-rules pass (A001) over the humanisation models — DELIVERED
2026-06-20 (v1.6 Phase A2, narrow scope). The additive boolean-flag
contributions (agogic, voice balance, the flag arms of harmonic tension)
now share one `sum_flag_contributions` applicator over a `FlagContribution`
tuple (`humanisation/analysis.py`). The continuous / non-commutative
formulas (rubato, envelope, motor, contour, metric, the articulation gate
chain) stay as local formulas by operator ruling — forcing them into a
data DSL would worsen the tuning surface. Byte-identical render.

Decide whether to reinstate the stochastic-drift and touch-variation
models as a *planner-side seeded* draw (the seed chosen in the planner,
the executor replaying it deterministically) -- the only A005-legal way
to add the "human imprecision" the design wanted. Omitted in the port.
