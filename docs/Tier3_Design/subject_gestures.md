# Phase S design — subjects that sing (v1_5, OD-A)

Status: RATIFIED (route c staged, S1->S2->S3); **S1 IMPLEMENTED
wire-but-zeroed 2026-06-12 (N7)**, awaiting the operator's
subjects-tab audition verdict. As-built S1 deltas from this design
(code wins):

- `gesture_pool_bias` is BOTH the score bonus (securing a gesture's
  per-rhythm pool slot against same-rhythm v8 candidates) and the
  positional promotion fraction in the shuffled pool the continuation
  consumes — the pool is rng-shuffled for per-seed variety, so a
  score bonus alone could not bias SELECTION (at 1.0 a surviving
  gesture always leads the pool; at 0 gestures are not instantiated
  at all, and the rng stream is untouched: byte-identity verified by
  .note/.mid hash on seeds 42 and 2026).
- Archetype subsetting per affect (the over-regularity risk
  mitigation) is NOT wired in S1 — gestures filter by metre and the
  km zone-duration bounds only; the v8 gates do the rest. Holds and
  all-step gestures die at the no-repeat/characteristic-leap gates by
  design (gates intact); the sweep's selection counts expose exactly
  which gestures can currently be heard.
- Instantiation is enumerated (leap = 3..4, back = -1/-2 per the
  data header), capped at KM_GESTURE_MAX_INSTANTIATIONS = 16 per
  gesture; direction is one rng draw per direction-free gesture in
  sorted name order (A005).
- Implementation: src/subject_generator/gestures.py; the seeds enter
  search_kopfmotiv through the identical gate path; the gesture name
  rides KopfmotivCandidate -> ContinuationCandidate ->
  GeneratedSubjectPair.gesture into the driver trace (D003), the
  subjects-tab candidate card, and tools/gesture_sweep.py's report
  (workflow/gesture_sweep.md).

## The problem

The OD-2 audition (2026-06-12) compared four weight vectors and the
operator judged every resulting subject "equally bland (and quite
poor)". The leap diet moved the stepwise census from 0.33 to 0.56
without touching what the ear cares about. Blandness is not a
weights problem.

Diagnosis: the v8 generator composes subjects as DEGREE SEQUENCES
SATISFYING CONSTRAINTS. Phase 1 enumerates kopfmotiv rhythm patterns
(km_rhythm_templates.yaml) with no knowledge of pitch; phase 2
brute-enumerates signed interval tuples over those rhythms, filters
(tonic cap, characteristic leap, span), and scores by transform
utility; phase 3 continues via CP-SAT whose objective rewards
abstractions — figure recurrence, span, direction, leaps, steps.
Nothing anywhere knows a GESTURE: no hammer-stroke triad, no mordent
turn, no lamento descent, no question-answer shape. Rhythm and
contour are decided by independent machinery and meet by accident.

The Andante figuration lesson (docs/Tier2_Architecture/
figuration.md, read 2026-06-12) names this exactly: "Baroque melody
is figure-driven, not rule-driven. Rules filter; figures generate.
Style is the distribution of figures, not their legality." v1.4
applied that to episode surfaces (Phase F); the subject — the part
the listener whistles — never got it.

## The dormant vocabulary

`data/subject_gestures/` has been LEGACY since the v8 search
replaced the old assembler, but its content is exactly the missing
layer, and it couples shape TO rhythm:

- `head_gestures.yaml` — 23 opening gestures in 6 archetypes
  (scalar, triadic, chromatic, rhythmic, compound, dance), each an
  interval-type sequence (step/skip/leap/back/hold) WITH its rhythm,
  a character tag, optional metre filter, optional forced direction,
  and chromatic-inflection hooks. E.g. rhythmic_hammer,
  chromatic_lamento_4, dance_gigue_leaps.
- `tail_cells.yaml` — 22 continuation cells (interval chain + net
  displacement + character) for fortspinnung chaining.
- `kadenz_formulas.yaml` — 7 cadential approach shapes (relative
  degrees + rhythm + archetype compatibility).

The affect files already carry `rhythmic_archetype` (Klage:
suspensive, Freude's archetype bias, etc.) — a ready-made coupling
from brief to gesture archetype, today consumed only by the rhythm
enumerator.

## Routes

**Route (a) — gestures seed the kopfmotiv search.** Each head
gesture compatible with the brief (metre filter, archetype vs the
affect's rhythmic_archetype and archetype_bias) is INSTANTIATED into
concrete (interval-tuple, rhythm) candidates: interval types resolve
per the gesture's direction rules (leap = 3..max_leap in gesture
direction, skip = 2, back = contrary 1-2, hold = 0; direction from
force_direction or the affect's ascending_bias via the existing
seeded rng — A005). These candidates join the v8 enumeration pool
and pass through ALL existing gates and scoring unchanged (D010
intact: the pair gate, tonic caps, leap requirements still filter).
A new tunable `gesture_pool_bias` (sg_tunables.yaml, default 0)
biases candidate ranking toward gesture-born candidates; at 0 the
pool ordering is byte-identical v8. Gesture-born candidates carry
their gesture name into the trace (D003) and the subjects tab.

**Route (b) — a subject-figure table in the Phase F format.** Author
a new diminution-style table for openings and consume it like the
episode figures. Rejected as the primary route: the gap-fill table
shapes INTERIOR motion between anchors; an opening gesture is not a
gap, and the format carries no rhythm coupling — the thing v8 most
lacks. It would also demand fresh curation while route (a)'s data
already exists.

**Route (c) — route (a) plus the continuation and the close.**
Stage 2: tail_cells become CP-SAT figure templates in phase 3 — the
existing kopfmotiv-interval figure machinery (solver step:
add_allowed_assignments + placed * figure_weight) generalises to
cell chains, rewarded per placed cell via a `tail_cell_weight`
tunable (default 0). Stage 3: kadenz_formulas shape the subject's
closing zone the same way (`kadenz_formula_weight`, default 0). Net:
gestures open, cells spin, formulas close — the full anatomy of a
baroque subject, all wire-but-zeroed, all auditioned before any
default moves.

## Recommendation

**Route (c), staged S1 -> S2 -> S3, each stage gated by a subjects-
tab audition.** S1 (head gestures) is the biggest audible win — the
opening IS the tune — and is self-contained; S2/S3 proceed only if
S1 survives the operator's ear. Every stage is a ruling-3 freeze
amendment ratified per stage; defaults stay zero until the operator
rules values, exactly the OD-2 protocol.

## Audition protocol (per stage)

1. Implement wire-but-zeroed; byte-identity verified by hash.
2. Sweep `gesture_pool_bias` (and archetype subsetting per affect)
   over the five seeds; publish per-gesture selection counts and
   census alongside.
3. Operator auditions in the lab's subjects tab (knobs already
   auto-scan; curate ranges in manifest.yaml at implementation
   time), rules values in chat.

## Risks

- Pool explosion: gesture instantiation multiplies candidates; cap
  instantiations per gesture (deterministic) and keep the existing
  kopfmotiv_top_k funnel.
- Gesture-born candidates failing downstream gates (CS interlock,
  answer derivation, D013 pair walk): they simply fall out of the
  pool; the v8 enumeration remains the floor. #0021 (the exordium
  degree/pl mismatch on unusual subject shapes) must be fixed FIRST
  — new shapes will probe that path harder.
- Over-regularity (one gesture dominating): selection across seeds
  is naturally varied by the seeded rng; per-affect archetype
  subsetting keeps Klage from opening like a gigue. If a single
  gesture still dominates a batch, apply the Phase F lesson (draw
  from the distribution) at the gesture level.

## Decision OD-A (for the operator)

- Scope: route (c) staged as recommended, route (a) only, or
  defer S2/S3 to v1.6?
- Confirm #0021 as a Phase S prerequisite.
