# Completed

## 2026-07-01 (23:12) — S2 step 1 -- productionize the Fortspinnung prelude generator

Ported the S1 "pure Bach" probe (eased_subject_generator.md appendix) into a
real src package: src/figuration/fortspinnung/ (engine + heads + figure +
period pure core; engines.yaml holds the descending-fifths circle + calibrated
low-register recipe as A003 data; audition.py is the interim mido shell).

Port fidelity is PROVEN: repro mode reproduces the operator-approved
s1_low.mid byte-for-byte (sha e3c6160f...). Guarded by
tests/fortspinnung_reproduction_test.py (golden tests/golden/fortspinnung/
s1_low.mid + a falsifiable reject: the divergent odd-note render must NOT match).

Operator ear-feedback this session: "s1_low is correct, but only bars 11
onwards" -- which maps exactly to the 5-note (odd) preludes (bar 11 = the first
5-note head). The shipped production selector therefore biases to odd-note
(5/7) running-16th triadic heads, so every prelude is bars-11 quality. New
audition D:\Downloads\s2_prelude_odd.mid (all seven preludes on 5-note heads).

Nothing on the compose path changed (new package + test only), so the corpus
byte-identity guard is unaffected; it becomes relevant at S2 step 5 (wiring the
generator in as the figuration model's core). Next S2 steps (each ear-gated):
cadence-formula library, moving bass (soft-cost solver), descending_step +
imitation engines, then the compose() wiring.

## 2026-07-01 (18:22) — I1 re-architected: Fortspinnung development in the dance's tongue (gait rhythm + soft-cost solver)

Re-architected I1 (finding 0119) after the operator ear-gated the first cut: the
episode-renderer approach produced invention-idiomatic rhythm (16th runs, dotted
jig figures -- "sounds Irish folk", "rhythm falls apart from bar 17"). Operator
ruling (architecture): Fortspinnung differs by model (dance != invention !=
toccata) -- same abstract verb, different realisation; reuse the model-neutral
SOLVER, realise the RHYTHM per model. render_episode is the invention's renderer;
a dance develops in the gait's rhythm.

Rebuilt: render_gait_development (figuration/gait_renderer.py) -- the gait melody
spun DOWN in a descending sequence, in the GAIT rhythm (reusing _phrase-rhythm
cell + walk + spell_and_emit), with the accompanying voice voiced by the soft-cost
solver.solve_voice on the SAME gait grid (melody fixed). periodic marks the
second-half body span (melody_develops) and render_body dispatches; the develop-
ment is a render_body MODE, not an episode -- no plan.episodes, no validator or
grid change. Reverted the episode_planner/plan_invariants changes of the first cut
(back to master byte-for-byte). Gate PERIODIC_USE_FORTSPINNUNG (default OFF).

Solver-contract details that were load-bearing: the melody rides a FrozenNeighbour
with reg_off = mel_open - bass_open (a bare ExistingVoiceGrid forces reg_off==0,
hiding the ~2-octave gap -> spacing violations) and oriented_intervals=True (an
above-neighbour's parallel fifth otherwise reads as a fourth and slips the veto);
open/close verticals pinned imperfect below the melody (_seam_bass_position) so no
parallel perfect slips into the medial/final cadence (the solver can't see the
abutting stamps). No fallback -- an infeasible solve asserts.

Pipeline evaluation. OFF byte-identical: byte-identity guard (minuet/chaconne/
prelude) green; minuet_C_42 .note == golden; imitative path untouched (reverted
files == master). ON valid: 0 hard errors across seeds 13/42/3331/7; development
bars render in {1/8, 1/4, 1/2} durations -- the 16th runs / jig figures of the
episode version are GONE. Tests: periodic_fortspinnung_test (incl. a falsifiable
RaisingCounterpointSolver proving the solver is the production route, plus
_seam_bass_position / _mark_development_span reject fixtures) + periodic /
figuration / byte-identity guard all green. lawcheck exit 0. Full runtests.cmd
still pending before integration.

BOB (perceptual): the first half is the minuet tune over its light bass; the
second half now spins that idiom DOWN in sequence -- same triple gait, same note
values (eighths and quarters, no jig, no scramble) -- over a more active,
solver-voiced counterpoint. It reads as "state, then develop" in one dance's
voice, not a texture graft. Whether the descent + solver bass reads as ORGANIC
growth (vs the first cut's folk syncopation, now removed) is a taste call with no
oracle -- the operator's ear. A/B in D:/Downloads (i1_minuet_C_{13,42,3331}_
{A_baseline,B_developed}.mid).

CHAZ (architectural): Fortspinnung is now realised in the periodic model's own
tongue -- render_gait's rhythm engine + the model-neutral soft-cost solver -- not
by borrowing the invention episode renderer. The shared jewel (the solver) is
reused; the divergent part (rhythm + ornament vocabulary) stays per-model, which
is the "renderers by type of music, one shared solver" shape the operator ruled.
The development is a render_body mode (A006/A008 hold; no plan.episodes, no
validator/grid change, sections tile unchanged). The reg_off / oriented_intervals
/ seam-knot details are the register-coordination the episode machinery used to
provide; done here explicitly for the two-voice dance texture. NEXT: operator
ear-gate; then figuration/toccata hosts and I2 on the same solver.

## 2026-07-01 (17:07) — I1 Fortspinnung development treatment (periodic) -- built, gated, ear-gate pending

Part B milestone I1 (component_refactor_plan.md) built on branch s/i1-fortspinnung
(finding 0119). The periodic model now develops its material by REUSING the freed
soft-cost CounterpointSolver + de-paired episode machinery (Part A): with
SERENDA_PERIODIC_FORTSPINNUNG=1 the binary second-half body span becomes a
spun-out development episode -- a one-bar motivic cell sequenced (descending)
through the harmonic grid by the driver's existing episode loop -- instead of a
restated gait tune. Fortspinnung is a SURFACE relation, not a composition_model
(genre_pluralism.md S6): the binary spine and I->V || V->I time-governor are
untouched, no registry entry.

What landed: PERIODIC_USE_FORTSPINNUNG gate (constants, default OFF); a shared
_assemble_spec extracted from plan_episodes so a new plan_development_episode can
build an EpisodeSpec from a hand-built skeleton with NO subject pair (A007);
periodic._development_cell (seeded cell, A005) + _plan_fortspinnung (carve the
second-half span, remove its figuration); validate_figuration/periodic_invariants
gained a defaulted `episodes` arg so figurations + episodes + cadences must tile
with no gap/overlap.

Pipeline evaluation. OFF path byte-identical: the byte-identity guard
(minuet/chaconne/prelude) is green, minuet_C_42 .note == golden, and an imitative
before/after diff (full seed 42) is byte-for-byte identical (sha256 94189369...),
proving the _assemble_spec extraction is behaviour-preserving. ON path valid: 0
hard errors across seeds 13/42/3331/7; the trace shows "1 episodes / Episode bars
9-14" with the gait in bars 1-6. Targeted tests green: periodic_fortspinnung_test
(31) + periodic/figuration/formal_planner/episode_planner_form (70). lawcheck exit
0 on every touched file. NOT run via pytest full suite (operator rule): runtests.cmd
still needs a full pass before integration.

BOB (perceptual): the first half is the minuet's tune over its light bass; the
second half now spins a short figure down through a descending diatonic sequence
into the final cadence -- a "state, then develop" shape rather than two stated
halves. The developed half is more contrapuntal and busier (91 vs 84 notes, seed
42) and carries a few residual-vertical roughnesses (a strong-beat unprepared
fourth or two), but no more than the legacy gait surface already does (seed 13:
8 warnings off vs 6 on). Whether the development reads as ORGANIC growth of the
opening rather than a texture graft is a taste question with no automated oracle
-- that verdict is the operator's ear. A/B pairs rendered to D:/Downloads:
i1_minuet_C_{13,42,3331}_{A_baseline,B_developed}.mid.

CHAZ (architectural): the treatment is entirely planner-side and reuses the
freed executor -- render_episode + the soft-cost CounterpointSolver -- via the
driver's existing model-agnostic episode loop, so no render path changed
(A006/A008/A009 hold; the model imports episode.episode_planner, the same
direction imitative already uses, A009-clean). No new composition_model, no new
time-governor: it is a surface relation layered on the binary spine. The one
structural generalisation -- episodes coexisting with figurations in a periodic
plan -- is carried by a defaulted validator arg and the owner map's existing
per-bar ownership; the pre-I1 (episode-free) periodic plan is byte-identical.
The episode-spec assembly is now shared (A007) between the imitative gap filler
and the development treatment.

NEXT: operator ear-gate on the D:/Downloads A/B set. If approved, ff to master +
follow maurice. Follow-ons (cheap on this seam): the figuration/prelude host;
quoting the piece's own head as the cell; then I2 (two-voice imitation by the
soft-cost route).

## 2026-07-01 (16:03) — Misfiled-primitives cleanup: gestures + rhythm_enum -> theory, fakes de-coupled, rhythm split

Three layering-cleanup issues fixed on branch s/theory-primitives (4 commits off
master 0f8b83f), all byte-identity-preserving. Followed the design ->
adversarial-verify Workflow pattern, then implemented + byte-verified each.

- 770c373 (#1a): git mv gestures.py -> theory/ + rewrite every importer. gestures
  is a theory primitive (imports only common.domain + theory.sg_constants), was
  misfiled in the CS engine.
- d34713c (#2): common/testing/fakes.py stopped reaching into subject_generator
  engine PRIVATES (_bar_length/_Event/_midi_name). Hoisted NoteEvent + midi_name +
  NOTE_NAMES to a new common/note_event.py (infra); _bar_length was a duplicate of
  theory.metre.bar_length (dropped). The writers alias the old private names so the
  ~14 legacy importers stay byte-identical.
- 0ec2bd4 (#1b): git mv rhythm_enum.py -> theory/ + rewrite importers. This CUT
  the last figuration -> subject_generator edge to ZERO (grep-verified). With #1a,
  the component-map's ~theory strand into the engine is fully severed; only
  exordium (legitimately imitative) remains on the engine.
- 6159a97 (#3): split the 623-line theory/rhythm_enum.py into 5 focused theory
  modules (shape/partition/order/km_templates/enumerate), each <=80 stmts / fns
  <=30. Two >30 functions factored by behaviour-preserving extraction
  (_palindrome_ordering; _orderings_for_zone/_accept_patterns). Direct-rewrite, no
  L018 re-export shim; clean DAG.

Pipeline evaluation. Byte-identity guard (minuet/periodic, chaconne/variation,
prelude/figuration): ALL IDENTICAL at every commit. Because the rhythm_enum KM
machinery + _order_kopfmotiv are IMITATIVE-ONLY (not on the figuration guard's
path), an imitative same-branch before/after diff was the load-bearing gate for
#1b + #3: invention_C_42 byte-for-byte IDENTICAL (sha256 282a0005...).

BOB (perceptual): nothing to assess -- byte-identical corpus (guard) AND
byte-identical imitative path (invention_C_42). No sound changed.

CHAZ (architectural): the two theory primitives (gestures, rhythm_enum) are out of
the engine and in theory where they belong; figuration no longer imports
subject_generator at all. The test-fake layering inversion (infra reaching into
engine privates) is gone -- the .note output primitives (NoteEvent, midi_name)
live in common. The 623-line rhythm module is five cohesive <=80-line modules.
Net: the last misfiled-primitive strands the component-map refactor set out to cut
are cut; the engine is no longer a hub for theory or output primitives.

lawcheck exit 0 on every touched file. NOT run via pytest (operator rule): the
rhythm/gestures/fakes tests need runtests.cmd before/after integration. DEFERRED:
tools/gesture_sweep.py (dead/broken CS tool -- spawned finding).

## 2026-07-01 (15:59) — callgraph: interactive dark call-graph explorer

Added `tools/callgraph/` â€” renders the source tree as a dark, clickable HTML
call-graph site (pyan3 -> Graphviz SVG -> inlined in a dark HTML shell).

- Overview: force-directed (neato) package map, nodes sized by code volume,
  edges = uses aggregated to package->package, coloured by caller. `common`
  excluded by default (leaf utility everyone calls -> pure clutter).
- Drill: per-package hierarchical (dot) view of functions + calls; cross-package
  calls collapse to clickable boundary folders; each function links to its
  declaration via `vscode://file/<path>:<line>` (recovered from pyan tooltips).
- Nav chrome (overview button, title, fit-width) is HTML/CSS, not injected into
  the SVG -- the earlier SVG-injected button scaled with the drawing and blew up
  on large graphs.

Modules: model (parse), graphs (build overview/drill dot), htmlwrap (dark shell),
theme (colours), build (CLI orchestrator). Test: callgraph_test.py (6 checks,
falsifiable -- fixture carries a `common` edge the exclusion must drop). Verified
end-to-end on this branch's src (21 pages) and headless-rendered for visual check.

## 2026-07-01 (14:44) — Phase 4 + Part A COMPLETE: CounterpointSolver port + de-pair render_episode

Phase 4 -- the load-bearing unlock -- landed on `s/component-map` as four commits,
completing Part A of the component refactor (all shell + service ports + the
episode-engine de-coupling). The engraved corpus is byte-identical throughout.

- `276bc3e` Phase 4c -- DE-PAIR render_episode. A read-only 4a discovery workflow
  (+ my own grep) proved the `pair: GeneratedSubjectPair` parameter was DEAD:
  the pair is consumed entirely at PLAN time (episode_planner.extract_paired_skeleton
  builds EpisodeSpec.skeleton); render_episode + every render_* helper read only
  spec.skeleton/scoring/grid/metre/seams. Two tests already passed `pair=None
  # unused by the renderer`. Removed the param + its import + the driver arg.
  The episode engine is now callable from EpisodeSpec + skeleton + HarmonicGrid
  with NO pair -- the render-side unlock Part B I1 needs.
- `bc2247c` Phase 4b -- CounterpointSolver Protocol + soft-cost default
  (src/counterpoint_solver.py; skeleton-typed inputs, lazy engine import, A009
  layer-safe). + a_solver_result builder.
- `36a26bd` Phase 4d -- inject the solver into the episode renderer. render_episode
  gains `solver=DEFAULT_COUNTERPOINT_SOLVER` + loads SolverConfig ONCE; both ride
  _EpisodeContext, so all 8 episode solve sites route through
  ctx.solver.solve_voice/solve_pair(config=ctx.config) instead of the bare
  solve_episode_* functions (no site lazy-loads solver_config.yaml now). Fakes +
  falsifiable tests (RaisingCounterpointSolver makes render_episode RAISE = proof
  the port is the production route; the #0069 organum test now forces the joint
  failure by injection, not a monkeypatch).
- `f9a9c36` Phase 4d -- CpsatCounterpointSolver, the retained CP-SAT provider slot.
  It REFUSES (both methods assert) rather than fabricate: solve_pitch_sequence
  takes a subject MelodicSpec (kopfmotiv/zones/contour), not episode counterpoint;
  there is no faithful episode->SolverContext mapping, and a well-formed adapter
  would drop the knots/partner/chord-context -- the plausible-but-wrong path the
  codebase forbids. The selectable-CP-SAT seam exists; the fabrication does not.

Pipeline evaluation. Episodes are IMITATIVE-ONLY, so the byte-identity guard's 3
pieces (periodic/variation/figuration) give ZERO episode coverage -- guard-green
is hygiene, not evidence. The real gate (operator-accepted, GO-WITH-CAVEATS) is a
same-branch imitative before/after .note diff: invention_C_42 is byte-for-byte
IDENTICAL (sha256 282a0005...) before and after the 4d rewire, proving the
config+solver injection is inert on the imitative path. Guard also all-IDENTICAL
at every commit.

BOB (perceptual): nothing to assess -- the corpus is byte-identical (guard) and
the imitative path is byte-identical (invention_C_42 smoke). No sound changed.

CHAZ (architectural): the episode engine's last two couplings are severed. It no
longer requires a GeneratedSubjectPair (the pair was a dead pass-through; the
skeleton on EpisodeSpec is the real input), and its solver is an injected Protocol
rather than a hardcoded call to solve_episode_*. The soft-cost counterpoint solver
is now reusable/swappable by any caller -- Part B I1 can drive the episode
machinery from periodic/figuration. The CP-SAT provider slot is honest: it names
the impedance mismatch and refuses rather than pretend to be a drop-in. End of
Part A: every in-scope component is isolation-testable and imitative-free; the
corpus is byte-identical to master; no music has changed.

lawcheck exit 0 on every touched file; port-routing + organum-fallback +
CP-SAT-refusal smoke-tested. NOT run via pytest (operator rule): the new/updated
episode + port tests still need runtests.cmd before integration.

NEXT: Part B I1 (ear-gated) -- wire the now-free soft-cost solver + episode
machinery into periodic/figuration as a Fortspinnung treatment. Byte-identity ends
here; the operator's ear is the gate. Also flagged: tools/section_demo.py is a
pre-existing broken/dead demo (task spawned).

## 2026-07-01 (12:42) — Phase 3 service ports: FigureSource, GestureVocab, SubjectSource

Component refactor Part A, Phase 3 -- the two cache-fronting service ports plus
the subject-engine port -- landed on `s/component-map` as three commits
(`4463af1` FigureSource, `7c2b2f9` GestureVocab, `af84c12` SubjectSource + the
service-fake split). All behaviour-preserving; the engraved corpus is unchanged.

Each port followed the established design -> adversarial-verify -> implement ->
byte-verify pattern (a read-only Workflow per port; both agents read the
worktree). Function-parameter injection, real default beside the Protocol, a
fake, and a falsifiable test:

- FigureSource (episode/figure_select.py): `figure_targets_for_voice` grows
  `figures: FigureSource = DEFAULT_FIGURE_SOURCE`; the pure entry no longer
  reaches the `_melodic_cache`/`_bass_cache` module globals. MINIMAL cut -- Phase
  4 threads `figures` through `render_episode` when it de-pairs the renderer.
- GestureVocab (figuration/melody_core/melody_head.py): `choose_head` grows
  `vocab: GestureVocab = DEFAULT_GESTURE_VOCAB`; the mined-head `_pool_cache` is
  behind it. Sole caller (periodic, gated OFF) untouched.
- SubjectSource (new src/subject_source.py): `ImitativeModel.generate_pair`
  draws its pair through an injected `SubjectSource`; the default lazy-imports
  the CP-SAT engine, so the module has no static subject_generator edge.
  `exordium_writer` sheds its module-level `generate` import (moved lazy into
  the CLI `main()`), so importing the .note/.mid writers no longer pulls the
  CP-SAT engine onto the module-load path.
- Service-port fakes moved to common/testing/service_fakes.py (the third fake
  would have breached the M008 80-statement cap; Kind 3 vs Kind 4 boundary).

Pipeline evaluation (byte-identity guard, run by composing the 3 in-scope
pieces):
  minuet_C_42 IDENTICAL / chaconne_Am_42 IDENTICAL / prelude_C_42 IDENTICAL.

BOB (perceptual): nothing to assess. The .note corpus is byte-for-byte the
pre-Phase-3 corpus, so the sound is identical -- this is an isolation refactor,
not a musical change.

CHAZ (architectural): three behavioural boundaries that were reached as module
globals or import-time couplings are now injected Protocols with fakes. The
diminution-figure tables, the mined head-gesture pool, and the CP-SAT subject
engine are dependencies of the pure entries rather than ambient state. The
notable structural win is severing subject_generator from the output-writers'
module-load path: the .note/.mid shell no longer drags the planner-side CP-SAT
engine in at import. Part A now has all shell ports (Phase 2) + the two service
ports (Phase 3); the remaining coupling is the load-bearing one -- the episode
engine locked to a GeneratedSubjectPair by call-path -- which Phase 4's
CounterpointSolver de-pair addresses.

lawcheck exit 0 on every touched file; ASCII-clean (no L019 debt in any touched
file). Injection + reject paths smoke-tested per port. NOT run via pytest
(operator standing rule): tests/{figure_select_source,gesture_vocab_port,
subject_source_port}_test.py + the service_fakes split still need `runtests.cmd`
before integration.

NEXT: Phase 4 (CounterpointSolver port + de-pair render_episode) -- highest risk,
last in Part A. Then Part B I1 (ear-gated, needs the operator).

## 2026-07-01 (11:38) — Reconcile humanisation.md with shipped code

Doc drift is a defect (CLAUDE.md): brought docs/Tier5_Guides/humanisation.md
back in line with src/humanisation/ and data/humanisation/. Verified every
claim against the code via a 7-way parallel audit before editing.

Status block (was "2026-06-17"): rewritten.
- Implemented, now stated: keyboard shaping (Modules 1-5); and the
  sustained-instrument continuous-control stack (curve.py per-voice dynamic
  curve + messa-di-voce bloom; abstract articulation labels -> keyswitches;
  per-target CC/keyswitch config in data/humanisation/targets/ via target.py)
  -- the 2026-06-21 Addendum's "open problem", built since the status was
  written. Â§4.2 Attack Shaping is DONE (it IS the curve.py bloom).
- Still unbuilt, stated precisely: Â§2.5 stochastic drift + Â§3.5 touch
  variation (params round-trip but are inert -- no code reads them; gated on
  validation C2/C3); vibrato (infra only: VoiceCurves.vibrato always None,
  only sine_baroque declares CC21); the whole Validation Strategy.

Â§5.1 excerpt refreshed to verbatim harpsichord.yaml (the old 18/20 ms and
70-90 velocity numbers never shipped; real values 28/46 ms, 38-102). Added
the harpsichord (+) baroque merge note (default_gate 0.68, melody_legato 1.32,
metric_articulation 0.4, notes-inegales come from the style layer). Fixed the
false "clavichord wider velocity window" claim -- 50-95 is the NARROWEST.

Implementation Plan (six-week greenfield, all done) replaced by a Remaining
Work list: R1 RNG models (gated), R2 vibrato population, R3 analysis-layer
drift reconciliation (missing is_appoggiatura/resolution_quality/
needs_emphasis, motor hand-cross, unread rubato_cadence_start), R4 Validation
Strategy.

Docs-only: no code or behaviour change, so no pipeline run / Bob-Chaz
checkpoint (nothing rendered).

