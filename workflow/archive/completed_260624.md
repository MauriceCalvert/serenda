# Completed

## 2026-06-24 (23:29) — subject_generator decomposition COMPLETE (§7 Waves 1-4) + fugue entry-overlap fix

The full Â§7 decomposition (docs/Tier3_Design/subject_generator_decomposition.md)
shipped, byte-identical throughout. Master+maurice @ ea13555.

WAVE 1 â€” proof corpus + dead fields. Byte-identity guard broadened to 12
countersubject-exercising inputs + a CP-SAT model-snapshot instrument
(str(CpModel.Proto()) golden, proven deterministic under ortools 9.15). Dead
ObjectiveWeights.oblique_motion_bonus + SolverContext.ascending_bias removed.

WAVE 2 â€” generate.py _generate_single_seed god-function 413->~39 lines
(_prepare_seed + _try_candidate, pure-core, rng-by-ref documented). kopfmotiv
scoring is now a viewpoint registry (kopfmotiv_viewpoints.py) + km_types value
module; the two asymmetries (sequence==n_transposable_levels rename; melodic
weighted-but-tie-break-excluded) encoded, with a score-equivalence fixture that
caught a ULP drift.

WAVE 3 â€” SolverContext 27-field god-object -> 5-field container
(MelodicSpec/RegisterBounds/CounterpointSpec). Model-snapshot byte-identical
(the decisive proof for a pure regrouping).

WAVE 4 â€” designed by an 8-agent adversarial workflow (recon -> 3 designs ->
adversarial judge -> synthesis) that caught a witness gap (snapshot saw only
single-fixed-voice; live uses two) -> sub-wave 4a-0 broadened it first.
4a-1 split ObjectiveWeights -> +CounterpointWeights (6th SolverContext field).
4a-2 wrapped the entire model build into BuildState + a 25-entry ordered
ModelContribution list (byte-identical first try, no bisect). 4b relocated the
7 CS contributors to cs_contributions.py behind the solver_seam.py leaf,
breaking the solver<->countersubject cycle; solve_pitch_sequence is now
CS-agnostic (grep-proven). A deliberate-reorder falsifiability fixture proves
the order-gate bites.

SEPARATE: #0091 fixed â€” fugue_2/Am/seed 42 aborted compose() on overlapping
development entries (D015 violation); the scheduler now avoids taken bars and
the post-condition logs-and-drops instead of asserting.

Bob (perceptual): nothing new to hear â€” every guard input is byte-for-byte the
prior output; this was structure-only. Chaz (architectural): both couplings the
churn analysis flagged are now seams â€” solver is a CS-agnostic constraint engine
fed CS contributions; kopfmotiv search and objective scoring meet at a value
type + a viewpoint registry. SolverContext/ObjectiveWeights are decomposed.

OPEN follow-ups (filed, not done): #0092 (Bob ruled RESTORE the dead
suspension/SBD blocks â€” output-changing, operator-auditioned, NOT in this
byte-identical program); #0093 (Tier4 doc staleness); #0094 (model-snapshot
gate is opt-in â€” wire into pre-commit). The operator's lab-UI + km-parameter
rework notes are in todo.md (ear-gated).

## 2026-06-24 (22:58) — Wave-4b: relocate CS contributors -> solver CS-agnostic

v1.7 Wave-4b: relocated the 7 countersubject-specific ModelContribution
contributors out of solver.py so solve_pitch_sequence's BODY is CS-agnostic.

Split into three modules to break the import cycle (countersubject.py already
imports solve_pitch_sequence from solver.py, so the CS contributors cannot live
in countersubject.py):
  * solver_seam.py (LEAF) -- the shared seam: the 7 input dataclasses
    (FixedVoice/ObjectiveWeights/CounterpointWeights/MelodicSpec/RegisterBounds/
    CounterpointSpec/SolverContext), the ModelContribution protocol, BuildState,
    the ABORT sentinel, _PERFECT_DEGREE_CLASSES + _build_parallel_forbidden_pairs.
    Imports only stdlib/cp_model/harmony/metre/sg_constants -- never solver,
    countersubject, or cs_contributions.
  * cs_contributions.py -- the 7 CS contributors (idx 1, 2, 11, 12, 22, 23, 24),
    importing only solver_seam + leaf modules. Never imports solver/countersubject.
  * solver.py -- keeps _build_core_spine + the 18 core contributors + the ordered
    _CONTRIBUTORS list + the solve_pitch_sequence driver; imports the seam and
    the CS contributors and RE-EXPORTS every public seam name (ABORT, BuildState,
    ModelContribution + the 7 dataclasses) so countersubject/generate/continuation
    and every test that does `from subject_generator.solver import X` resolve
    unchanged. No importer's import line had to change.

Import DAG (acyclic): solver_seam (leaf) <- {solver, cs_contributions};
cs_contributions <- solver. Nothing imports solver back from the seam side.

Pure code-move + import restructure; the built CP-SAT model is unchanged. The
_CONTRIBUTORS list order is byte-for-byte preserved.

PROOFS:
  * Model-snapshot golden (SERENDA_MODEL_SNAPSHOT=1): 17 passed, byte-identical,
    NO golden regen -- the decisive emission-order proof.
  * Import sanity: solver/countersubject/cs_contributions/generate/continuation/
    solver_seam all import with no ImportError / no cycle.
  * Agnosticism grep: ZERO of {counterpoint,suspension,contrary,stretto,
    dissonance,parallel} tokens in solve_pitch_sequence's body. The only
    suspension-token hits in core contributor bodies (idx 8 _DegreePlCoupling,
    idx 14 _OscillationRepeatBans) are comments on the sanctioned one-directional
    st.rep_bool reads (spec sec 7 #4's documented asterisk), not CS logic.
  * New falsifiability fixture tests/cs_contributor_reorder_test.py: swaps idx
    23/24 in a COPY of _CONTRIBUTORS and asserts the built model text CHANGES
    (RED on swap), with a no-op-swap control proving the assertion is
    non-vacuous; the real list stays deterministic (green). 3 passed.
  * Byte-identity guards (not sinfonia): 12 passed, .note byte-identical.
  * Full suite: 807 passed, 7 skipped.
  * validate.py: OK (89 findings valid).

Bob (perceptual): no audible change is possible. The engraved .note output is
byte-for-byte identical to the pre-refactor head (the model-snapshot golden and
the .note byte-identity guards both confirm it), so every piece sounds exactly
as it did before -- same notes, same rhythm, same counterpoint.

Chaz (architectural): solve_pitch_sequence's body now contains zero
countersubject logic. The CS contributors moved to cs_contributions; the shared
seam moved to the leaf solver_seam; the cycle is broken by the leaf. solver.py
re-exports every public seam name, so no downstream importer's import line
changed. var-creation-index order and add_*/objective-append ordinals are
unchanged (proven by the model-snapshot golden), so byte-identity holds. The
one honest asterisk is the sanctioned st.rep_bool read by core idx 8 + idx 14
(core reads a CS-published handle one-directionally), documented in-code.

## 2026-06-24 (20:14) — Wave-3: decompose SolverContext into MelodicSpec/RegisterBounds/CounterpointSpec

v1.7 Wave-3: decomposed the SolverContext god-object (27 fields after the
Wave-1 dead-field removal; M004 threshold 15) into three named frozen
sub-objects -- MelodicSpec (16), RegisterBounds (5), CounterpointSpec (4) --
with objective_weights + time_limit_ms left top-level. SolverContext is now a
5-field container; the solver reads ctx.<group>.<field>.

Pure field-regrouping, byte-identical by construction. inversion_distances
classified into MelodicSpec (read by consonant_cs_degrees on every strong
beat even with zero fixed voices, the tonic-chord seed -- NOT CS-only); the
shared core fields strong_indices/metre/durations/zone_onset/harmonic_slots
live in MelodicSpec and the CS terms read them one-directionally.

Updated all 8 construction sites (continuation.py x2, countersubject.py,
and the 5 test builders incl. _make_ctx's flat->grouped partitioner driven
off dataclasses.fields). Updated the Tier4 spec dataclass block and the
ctx.<group>.<field> access references in Tier4 + pitch_realization.md; filed
#0093 for the pre-existing Tier4 return-shape/ObjectiveWeights staleness.

PROOFS: model-snapshot golden byte-identical (SERENDA_MODEL_SNAPSHOT=1, 7
passed -- the decisive proof for a pure regroup); fast guard subset 12 passed
byte-identical (not sinfonia); sg_solver + susp + cs_prefix_hold 25 passed;
validate.py OK. Full suite (incl. sinfonia) still needs runtests.cmd.

## 2026-06-24 (16:52) — Close #0090: unify renderer/solver crossing + dissonance taxonomy

New leaf episode/voice_leading.py single-sources is_crossed() and the diatonic
dissonance_class() classifier (+ rehomed TRITONE_PAIRS_*); renderer
(_uncrossed_opening_knots, was_crossed, _decouple_locked_knots) and solver
(dissonance_at_departure, voice_crossing_cost) consume it, each keeping its own
strong/weak-beat + cost policy. Facade re-exports TRITONE_PAIRS_* unchanged.
Byte-identical (guard 6/1) â€” the two forks had NOT drifted. Suite 770. Closes
the last queued item from the architectural-hygiene cycle.

## 2026-06-24 (16:17) — Architectural-hygiene cycle: episode_renderer physical split (cycle complete)

Completes the cycle. episode_renderer.py split 3410->302-line facade + 8
render_* modules (solve/types/grids/knots/seams/middle/repetition/free_tail),
clean import DAG, no forced cycles. Facade re-exports the full public +
test-reached surface; one monkeypatch test re-pointed to the new call site
(patch-at-source). Byte-identical (guard 6/1), full suite 762, validate OK.

Both episode monsters are now gone: solver 3053->163 facade (+5), renderer
3410->302 facade (+8). master+maurice in sync.

## 2026-06-24 (15:31) — Architectural-hygiene cycle (Waves 0-2): guard, dead-code, DRY, module splits

Operator finding: issue-resolution time rising steeply from code bloat. A
deep four-front analysis (episode_renderer, episode_solver, cross-file
duplication, churn/dead-code) re-aimed the cause away from raw file size to:
forked logic that must be hand-synced, god-functions blocking local
reasoning, cross-file duplication forcing lockstep edits, and dead-code
noise. Two operator rulings: constants tiered-by-reach (amended the CLAUDE.md
law); side effects = pure core / I/O at edges (humanisation RNG stays).

Executed as gated waves of disjoint-file agents, every step proven
byte-identical against a new engraved-score byte-identity guard.

Wave 0 â€” byte-identity guard (5 canonical inputs, one per composition model,
engraved .note via compose(humanise_profile=None); falsifiability self-test;
*.note marked binary). Dead-code: -1016 LOC, 18 unreferenced symbols + 2
orphan modules removed (#0089).

Wave 1 â€” parallel-perfect detection de-forked: _walk_parallel delegates to
is_parallel_perfect_pair authority (#0087). Theory constants collapsed to
single homes per tiered-by-reach; continuity_weight folded into
ObjectiveWeights (#0088). Figuration emit-tail extracted to _emit.py.

Wave 2 â€” episode_solver split 3053->163-line facade + solver_types/costs/
constraints/path/pair; melodic cost terms single-sourced (with an inline-vs-
function equivalence test for _find_path's perf-critical loop). Figuration
base-position skeleton -> _skeleton.py. subject_generator: __all__ on 22
modules, purity audited clean, coupling decomposition design note delivered.
episode_renderer: render_episode god-function decomposed 1213->~80 statement
lines (pure-core accumulators via frozen _EpisodeContext/_RepetitionOutput);
extracted _render_repetition/_render_free_tail/_solve_with_window_escalation.

Final integrated tree: byte-identity guard 6/1, full suite 762 passed,
validate OK. Bob (perceptual): nothing new to hear â€” all five canonical
pieces are note-for-note identical; this was structure-only. Chaz
(architectural): the cost-evaluation and theory-constant forks are closed at
source, the two episode monsters' god-functions are gone, public surfaces are
explicit (__all__) behind preserved facades.

Outstanding: episode_renderer.py is still one 3410-line module (god-function
decomposed but extracted functions not yet moved to render_*.py modules) â€”
queued in todo.md. #0090 filed (renderer/solver crossing+dissonance taxonomy
fork, deferred). subject_generator coupling restructure is future work.

## 2026-06-24 (11:27) — Dance idiom model — design doc

Wrote docs/Tier3_Design/dance_idiom_model.md â€” the complete, code-ready design for composable dances by parameterisation. A dance is a metric-rhythmic idiom fragment (metre/upbeat/rhythm-fingerprint/felt-beat tempo) overlaid via data/dances/<name>.dance.yaml, binding to an existing Form model (periodic/variation/imitative) â€” no new composition_model. Governing principle: the brief is sovereign (every brief realisable; inert parameter = defect). Covers overlay precedence, the rhythm_profile-as-bias (D005), the tempo/beat_unit conversion, the anacrusis/upbeat seam, the metre accent seam, ground_type for chaconne vs passacaglia, and the lab surface (optgroup keyed off the dance: field + a {dance} manifest group). Embeds findings F0083 (upbeat blocker), F0084 (accent must bite, with falsifier), F0085 (compound-metre gait spike), F0086 (byte-identity guard). No code yet, per operator.

## 2026-06-24 (10:52) — Lab manifest aborts for subjectless genres (#0082)

The real cause of "lab only displays titles" (the #0078 changed-only fix
addressed a different, secondary dead-end). For prelude/minuet/chaconne
the /api/manifest call threw and the frontend swallowed it silently, so
no knob panels rendered.

Root cause: manifest.yaml's genre widget curates subject_length_bars,
read from data/genres/{genre}.genre.yaml. That key exists only for
imitative genres; figuration (prelude) and variation (chaconne, minuet)
omit it by design (documented in prelude.genre.yaml). build_manifest
resolved it with get_at, which asserts on a missing key â€” aborting the
ENTIRE manifest, not just the one knob.

Fix at source: lab_core.has_at (non-asserting path probe); curated
entries may set optional:true and are omitted when the key is absent
(required knobs with a missing key still throw â€” typo safety). manifest
.yaml marks subject_length_bars optional. Frontend loadManifest now
shows a red banner on failure instead of a blank page (D003). The
failing genres were untested â€” every build_manifest check used
invention/fugue_2; added an all-genres regression + has_at truth table +
optional-omit + still-throws fixtures.

Verified on a live fixed server: prelude/minuet/chaconne now return 11
groups; prelude's genre panel omits subject_length_bars, invention keeps
it. Tests 22/22 in lab_core_test; validator 77 OK.

Bob: nothing to hear â€” no notes, plan, or render changed. Bob abstains.

Chaz: the defect was a rule-data overreach (A003) â€” a curated knob
asserted genre-uniformity for a genre-specific key. The fix keeps the
data declarative (an optional flag, not code branching on genre) and
falsifiable (required missing keys still abort). The second fault, a
silent load failure presenting as a blank UI, is closed at the boundary
where the error crosses into the client (D003), not patched downstream.

NOTE: full pytest suite not run (operator runs runtests.cmd); change is
lab-scoped python + the static HTML.
## 2026-06-24 (12:25) — Joint-3 consort solver + three-voice coverage (#0081 dropout)

Built approach A (OD-1): `solve_episode_joint`, the K co-equal-voice joint DP on
the merged attack grid (all-pairs spacing/parallel/crossing/dissonance vetoes +
each voice's full melodic cost, beam-pruned), and wired it into the consort so a
three-free-voice episode rep is co-optimised jointly instead of layering the
middle reactively. A Phase-1 quality spike (tools/joint3_spike.py) cleared it on
all 13 real seed-42 episodes (feasible, middle always sounds, beam 500). Then
closed the rest of #0081's silence â€” which the diagnosis showed was NOT the
episode middle but four coverage gaps: the episode free tail, the cadence
(rendered 2 voices), and the stretto entry (third voice silent). A shared
`layer_interior_voice` (the surviving frozen-fold solve) now fills the cadence
and entry interiors; the free tail layers its middle. Result: every bar from
voice-entry onward sounds three voices (only the legitimate exposition entrances
stay thin). 2-voice corpus byte-identical (invention/minuet/chaconne hashes);
falsifiable tests/joint_solver_test.py (coverage + parallel-free + a pinned
parallel-octave it must reject). 65 solver + 42 renderer tests green.

== Bob (perceptual) ==
The development no longer collapses to two thin lines with a hole through it: the
interior voice sings continuously from the first full entry to the close, the
cadences and the stretto entries are full-voiced, and the texture reads as a
real three-part consort rather than a duet with gaps. Two blemishes remain to
the ear: the bass climbs into the middle of the texture in the A-minor episode
and at the deceptive cadences, so the floor sounds thin there; and a couple of
cadential downbeats have a faintly tart fourth in the inner voice. Not yet
auditioned with the soundfont â€” presented for the operator's ear.

== Chaz (architectural) ==
The reactive sequential layer (approach B) is replaced in episode reps by the
co-equal joint-K DP (approach A); the frozen-fold solve survives, now as the one
mechanism for legitimately-prior voices (the cadence's structural outer pair, the
subject statements) via a single shared `layer_interior_voice`. The 2-voice path
never enters the new code, so the corpus is byte-identical by construction. The
residual `range` faults (35-72 per consort seed) are upstream of the solve â€” the
planner's register anchor clusters the consort voices (#0081 now blocked_by
#0079); the joint solve faithfully respects the anchors it is handed. The few
interior-fill parallels/fourths are the stamp-interior frozen-fold meeting the
strict pairwise checker at squeezed cadence registers, plus a spelling leak.

## 2026-06-24 (10:37) — Operator ear 2026-06-24: woven>round_robin; bars 16-18 hollow = #0081

Operator audition 2026-06-24 of the Phase-4 renders (sinfonia seed 42):

- WOVEN preferred over round_robin by ear ("better; bars 10-12 nice").
  Phase 4's seed-varied lead rotation is an ear win on this seed â€” a
  signal toward making woven the default after broader (multi-seed)
  audition. Not flipped yet (one data point; plan ground rule: defaults
  audition first).
- Bars 16-18 "particularly poor" in BOTH renders (so not lead-rotation).
  Diagnosed from the .note: the middle voice (tenor) is SILENT bars 17-22
  (0 notes), and the bass voice sits at midi 71-79 (B4-G5) across 16-18
  with no foundation â€” the texture collapses to two lines stacked high
  over a hole. This is the deferred "middle silent ~17-22" rough edge;
  filed as #0081 (HIGH) with the concrete repro.
- The keyboard invention render is the known v1.6 duet "noodling" ceiling
  (byte-identical to master) â€” not from this work; included only as the
  no-regression check.

No code change this entry â€” diagnosis + finding. validate.py OK.

