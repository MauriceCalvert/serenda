# TODO

Loose work items without a single repro. Concrete defects go to
`workflow/findings/` (run `todo.cmd` at the repo root for the queue).

## Operator decisions needed

(none — all previously listed decisions were ruled 2026-06-11 and
live in v1_3_plan.md: D013 pair gate -> item 11 (option B, freeze
amendment signed off); criterion-2 gate -> item 10 (D012 severity
tiers, gate = zero ERRORS, pedal exemption amending R015).)

## Architectural-hygiene cycle (opened 2026-06-24)

Module-split / interface / purity work with no single defect repro (the
forked-logic, constant-drift and dead-code *defects* are findings
#0087–#0089). Rulings and the wave plan live in `v1_7_plan.md`
("Architectural-hygiene cycle"). All gated by the engraved-score
byte-identity guard; each item owns disjoint files and preserves its
public import surface. Waves 0–2 landed 2026-06-24, byte-identical
throughout (guard 6/1; full suite 762).

- **DONE — Split `episode/episode_solver.py`** — 3053→163-line facade +
  `solver_types/costs/constraints/path/pair`. Melodic terms single-sourced in
  `solver_costs`; `_voice_melodic_cost`/`transition_cost` call them; `_find_path`
  keeps its inlined hot loop (perf contract) with an equivalence test proving
  inline == function. Pairwise/hard fork left intact.
- **DONE — `figuration/` shared skeleton** — Wave 1 extracted the emit-tail
  (`_emit.py`); Wave 2 extracted the base-position setup (`_skeleton.py`).
  `__all__` on all three renderers.
- **DONE — `subject_generator/` interface + purity** — `__all__` on 22
  modules; purity audited (already compliant). Coupling investigation
  delivered as `docs/Tier3_Design/subject_generator_decomposition.md` (the
  solver↔countersubject / kopfmotiv↔objective restructure is future work,
  NOT to be split blind — see the note).
- **DONE — `episode/episode_renderer.py`** — the `render_episode` god-function
  decomposed (1213→~80 statement lines; pure-core accumulators via frozen
  `_EpisodeContext`/`_RepetitionOutput`), THEN physically split: 3410→302-line
  facade + `render_solve/types/grids/knots/seams/middle/repetition/free_tail`
  (clean import DAG, no forced cycles). Facade re-exports the full public +
  test-reached surface.
- **DONE — #0090** (renderer/solver crossing + dissonance taxonomy fork) —
  unified into leaf module `episode/voice_leading.py` (`is_crossed`,
  `dissonance_class`, rehomed `TRITONE_PAIRS_*`); byte-equivalent (the forks
  had not drifted).
- **DONE — `subject_generator` decomposition (§7 Waves 1-4)** — investigated
  (`docs/Tier3_Design/subject_generator_decomposition.md`) THEN built, all
  byte-identical @ea13555: generate.py god-function split; kopfmotiv scoring
  viewpoint registry; SolverContext/ObjectiveWeights decomposed; solver↔CS
  inverted via a `ModelContribution` protocol (CS theory in `cs_contributions`
  behind `solver_seam`, `solve_pitch_sequence` CS-agnostic). Wave 4 designed by
  an adversarial design workflow. Open follow-ups: #0092 (restore the dead
  suspension/SBD blocks — output-changing, ear-gated), #0093 (Tier4 doc),
  #0094 (model-snapshot opt-in gate). Optional remaining: a
  `nearest_pos_in_register(...)` util (~9 octave-search loops; register-clamp
  edge cases differ per site — byte-identity gates it).

## Lab UI improvements (operator notes, 2026-06-24)

Merged from the operator's `lab_improvements` scratch. Scope: `tools/lab`
(`manifest.yaml`, `static/index.html`, `lab_core.py`).

1. Top-bar **pieces | subjects** toggle: when *pieces* is selected, hide all
   subject widgets; when *subjects* is selected, hide all non-subject widgets.
2. Hide any widget that is empty for the current selection (e.g. genre
   chaconne).
3. Tension-curve points show a hand cursor on rollover but cannot be changed —
   make them draggable/editable.
4. The message window under the piano roll must be vertically resizeable
   together with the piano roll.
5. Countersubject widget: the strong-beat-dissonance control still defaults to
   0 — that was an acceptance-testing affordance, intended to be hardwired
   afterwards. See **#0092** (Bob ruled the SBD penalty should come off 0;
   restoration is output-changing and operator-auditioned).

## subject_generator parameter rework (operator notes, 2026-06-24)

Merged from the operator's `subject_generator_rework` scratch. These are
musical parameter-tuning intentions — they change output, so they are
**ear-gated (not byte-identity-gated)** and distinct from the structural
decomposition tracked in `docs/Tier3_Design/subject_generator_decomposition.md`.
Audition before any default moves.

- **kopfmotiv (km):** gesture pool = 0.5; min leaps = 1; min pool = 10;
  top-k = 5; quality-min = 0.9; leap floor = 4. Unify the per-genre span
  (fugue 5 / invention 9) into a single **span 5–12**. Remove `tonic_max`
  (the tonic-saturation cap).
- **subject line:** the ascending-bonus range 0..50 should **center at 25**;
  **delete** figure-regularity.

## Three-voice texture (Texture axis, milestone)

Add a third voice — see `docs/Tier3_Design/three_voice_texture.md`
(operator rulings TV-1 ADOPTED, TV-2 = sequential layering, 2026-06-23).
Chosen over M4 sectional because the blandness ceiling (#0070) is a
texture symptom, not a form one. Staged T0→T4 in the design doc:

- **T0** — `sinfonia.genre.yaml` (`voice_count: 3`) + thread voice_count
  through brief_resolver→formal_planner→scoring; observe the first hard
  break and confirm it matches the predicted seam order. (cheap reveal)
- **T1** — generalize episode context `ExistingVoiceGrid`→ a frozen
  multi-voice frame; fold `_find_path` cost terms over all frozen
  neighbours (DP state stays single-voice). Includes G2 (3rd exposition
  entry) and G3 (per-voice register budget).
- **T2** — cadence renderer N voices (drop `assert len==2`, indexed-voice
  template).
- **T3** — checker 3-voice rules over `_all_voice_pairs`.
- **T4** — integration + Bob→Chaz audition + the B→A escalation gate
  (does the reactive middle (G1) sound subordinate?).

Named gaps the operator has accepted up front: G1 middle voice reactive
not co-equal; G2 3-voice exposition unscoped; G3 register budget. A
joint N-voice DP (approach A) is the deferred purity upgrade, gated on
T4's ear verdict.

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
models as a true render-time RNG draw (fresh seed per render, logged so a
take can be replayed; pinning opt-in). Per the 2026-06-22 operator ruling,
A005 bounds the engraved music, not the performance pass, so live RNG is
legal here -- no planner-seeded replay required. Gated on C2 (add only if
the deterministic layer reads as mechanically regular). Omitted in the port.

## Future: corpus gesture extraction (BLOCKED — defer until SATB is nailed down)

Mine Bach's distinctive recurring figures from the SQLite corpus
(`D:\projects\Barok\barok\db\bach.db`, 1,883 pieces) and curate them into
the hand-authored gesture vocabulary (`data/subject_gestures/`). This is
the one corpus use consistent with the figure-driven architecture: it
outputs DATA for the generate side, never a learned solver objective or
structure learning (both proven dead ends across ~2 years of prior work).

The whole pipeline already exists across the codebase (datalayer, ILP
melody extraction, BarokV4 SIATEC/vocabulary); the only new component is a
cross-composer distinctiveness score ("frequent in Bach AND rare in
Haydn/Mozart/Scarlatti" = recognisably Bach). Acceptance is by ear +
provenance, not score reading (operator cannot read notation).

Full prototype-from-cold spec: `docs/Tier3_Design/gesture_extraction.md`.
Sibling survey notes (Strasheela applicator, CHORAL rule-taxonomy, and the
RULED-OUT Markov-constraints) are in the same Tier3_Design folder.

DO NOT START until SATB / four-part writing is nailed down (operator,
2026-06-20). This is fruit for a future version.

## Future: notation output — MusicXML / LilyPond (BLOCKED — off-plan; writer unbuilt)

Emit publication-grade score files (`.musicxml`, later LilyPond → PDF)
alongside the existing `.note` / `.mid` / `.trace`. This is **off the v1.6
plan** (which is ear-driven musical quality, not notation) and is gated on
a prerequisite that does not exist yet: there is **no `musicxml_writer.py`**
— only the spec `docs/Tier4_Specs/musicxml_writer.md`. Build it writer-first,
each rung shippable:

1. **`musicxml_writer.py` from its spec** — the whole serializer
   (pitch/divisions, rest gap-filling, key+time sigs, analytical lyrics),
   ~30 specced falsifiable tests. Wire into `driver.py`. *Until this rung
   exists there is nothing for the staff-layout work to amend.*
2. **`staff_layout` resolver — finding #0064** (now `superseded`, design
   preserved there). A format-agnostic, deterministic (A005) pure function
   `(notes, genre, scoring, thresholds) → per-note (staff_index,
   stem_direction)` at the output boundary (A006): keyboard genres engrave
   as one braced 2-staff part with register + hysteresis/min-dwell
   assignment, not N unbraced staves nor a crossing-blind voice→staff map.
3. **Tempo presentation — finding #0065** (affect-sourced tempo term for the
   score header; identical off-plan/notation status — recommend the same
   parked treatment when picked up).
4. **`lilypond_writer.py`** — shares the resolver's tags; `PianoStaff` with
   `\change Staff`, cross-staff beaming as the Rolls-Royce finish.

Acceptance for rungs 2–4 is by the resolver's **falsifiable layout tests**
(crossing note → expected staff; transient boundary-crosser → stays home;
mis-tagged fixture → REJECT), never by score reading — the operator judges
by ear and does not read notation.

DO NOT START until notation output is on-plan (operator, 2026-06-20). Fruit
for a future version.
