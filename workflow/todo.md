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
public import surface.

- **Split `episode/episode_renderer.py`** — extract `_render_repetition`
  and `_render_free_tail` from the 1097-line `render_episode` (thread the
  `cumulative_offset` / `leader_voices` / `figure_history` / `results`
  accumulators by explicit return); extract a `_solve_with_window_escalation`
  helper (four copies today). Tighten the public surface; purity pass.
- **Split `episode/episode_solver.py`** — costs / hard-constraints / path /
  pair behind a preserved `episode_solver` facade; unify the *melodic*
  cost terms only (`_find_path` inline block, `_voice_melodic_cost`,
  `transition_cost`) — leave the pairwise/hard fork intact (orientation-
  frame and hardness genuinely differ; `_find_path` inlining is a perf
  contract). Note `transition_cost` / `hard_constraint_cost` / `run_penalty`
  are production-dead, kept alive only as the tested reference surface.
- **`figuration/` shared skeleton** — extract the byte-identical spell-and-
  emit tail and the per-bar base-position setup shared by figuration / gait /
  ground into one helper; interface + purity pass.
- **Interface tightening** — `__all__` + privatise helpers across split
  modules so each exposes only what callers need.
- **Purity audit** — pure core / I/O at edges (ruling 2026-06-24): remove
  module-level mutable state and argument mutation in the realisation layer;
  confine I/O to driver / writers.
- **Investigate `subject_generator/` coupling** — the real churn epicentre
  (`solver`↔`countersubject` 0.48, `kopfmotiv`↔`objective` 0.53 co-change).
  Semantic coupling, not size; needs its own analysis before any refactor —
  do **not** split blind. Optional, higher-risk: a shared
  `nearest_pos_in_register(...)` util to unify the ~9 octave-search loops
  (register-clamp edge cases differ per call site — byte-identity gates it).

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
