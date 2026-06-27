# Completed

## 2026-06-25 (23:57) — F5 tessitura pass (contrapuntal-function model)

Built F5 of the contrapuntal-function model (docs/Tier3_Design/contrapuntal_function_model.md section 3.6) on s/cfunction. OFF the live path, byte-identical; the live wiring is F4b.

Two pieces:
- Planner derivation (planner/function_schedule.py): pure derive_tessitura_targets(schedule, bands) -> {(voice, phrase): target}, a realised diatonic position (base_pos + pl, #0059) derived from the assigned function -- lead -> high in band; walking -> low; filler -> the proportionate inner gap between the outer voices' band centres (clamped to own band, so a filler overlapping the lead's register is pulled down into the gap, the #0079 resolution); follower -> the lead's target clamped to its own band. Dispatch via a per-function deriver registry (A001, mirrors the executor REALISERS). Bands come from each voice's #0079-anchored base_pos + pl range (tessitura_bands_from_anchors). Falsifiable gate: the bands MUST descend by slot (the SATB ladder, FD-2) -- a mis-ordered caller is rejected by assertion.
- Executor register-pull (episode/function_realisers.py): new optional RealiseRequest.tessitura_target (default None) + a RegisterPull on the shared _VoiceCostBase; all four cost oracles add weight*|base_pos+curr_pl-target| per transition. With no target (every F3/F4a call + the whole keyboard/unscheduled path) register_pull is None, the term is 0.0, and the contribution is BYTE-IDENTICAL (0.0 is the float additive identity). The per-step weight + the lead/walking placement fractions are module-private first-guess constants (constant-scoping ruling), ear-tuned in F6.

Tests: new tests/function_tessitura_test.py (ordering, the filler-into-gap pull, follower-near-lead, registry coverage, ladder/voice-coverage/inverted-band rejection, the band bridge); extended tests/function_realisers_test.py (pull inert without a target; with one it adds exactly the weighted distance and vanishes at the target; it tilts a filler toward a low gap target). Smokes green: function_tessitura_test, the realiser register-pull + thematic-equivalence sweep, and joint_degeneracy_test (still byte-identical). validate.py clean.

Adversarial review (Workflow, 3 lenses: byte-identity / laws / correctness + synthesis): CODE clean -- byte-identity holds by construction, determinism holds, the falsifiable gate is present and tested, constants correctly module-private. Fixed the two doc-precision findings in this commit (section 3.6 said "contour cost" -> now "independent register-pull term"; scoped the "lead above inner filler" reading to the lead-at-top layout since the filler target is slot-geometric under FD-4). Dropped one finding (L019 non-ASCII -- a pre-existing dead-letter convention the file has carried since F1, not an F5 regression).

Bob -> Chaz: F5 is off-live and byte-identical, so Bob has nothing new to hear (no fabricated perceptual assessment). Chaz: the ownership split holds -- tessitura is a planner-derived target threaded as an inert-by-default executor term; the consort output does not change until F4b turns it on.

Operator must run (out of band, per "never run the suite"): runtests.cmd; the two byte-identity guards (pytest tests/byte_identity_guard_test.py tests/cs_byte_identity_guard_test.py -q; the 7 cs_* reds are the known #0102 baseline); the F4a degeneracy guard (pytest tests/joint_degeneracy_test.py -q); and the model snapshot (SERENDA_MODEL_SNAPSHOT=1 pytest tests/cs_solver_model_snapshot_test.py -q).

NEXT: F4b (executor structural + live wiring) -- the output-changing phase: switch the joint solve's merged-onset source to contribution.grid (heterogeneous grids, FD-10), turn on the computed walking/filler grids, thread lead_material (FD-5), and the F2 live wiring (FormalPlan FunctionSchedule field + phrase-grid sourcing + SEED_FORM_FUNCTION_SALT). Then F6 (operator-gated ear).

## 2026-06-25 (23:56) — Perf-render P0 — target descriptor layer

**Phase P0 of the performance-render build** (branch s/performance-render).

Landed the target descriptor layer, wired to nothing yet (pure new code):
- `src/humanisation/curve.py` â€” `ControlCurve` (breakpoint, piecewise-linear,
  [0,1] intensity; single-breakpoint = the keyboard constant) + `Breakpoint`,
  `constant_curve`. Falsifiable: rejects empty/non-monotonic/out-of-range.
- `src/humanisation/target.py` â€” `RenderTarget` (validation in `__post_init__`,
  L017), `VoiceCurves`, `build_target`, `load_target`. dynamic.mode encodes the
  plucked/sustained split.
- `data/humanisation/targets/{pianoteq_harpsichord,sine_baroque,gm_soundfont}.yaml`.
- Tests: curve_test.py + target_test.py (spec Â§5 row 1 rejections + the three
  shipped descriptors accepted). 21 passed.
## 2026-06-25 (23:26) — F4a: solve_episode_joint re-sourced from realiser contributions (byte-identical)

F4 split into F4a (refactor, byte-identical) and F4b (behaviour, output-changing),
mirroring the F3 split. F4a landed on branch s/cfunction.

**What.** solve_episode_joint now consumes a function-realiser VoiceContribution
per co-equal voice for that voice's attack DOMAIN (legal pls + soft-knot anchor)
and per-transition MELODIC COST, instead of open-coding grids/legals/contours and
calling _voice_melodic_cost inline. The merged event-timeline DP, the hard vetoes
(anti-stasis/suspension, spacing ceiling, parallel-perfect HC3/HC6, pre-cadential
dissonance), the pairwise vertical terms (motion, direct-perfect, spacing,
crossing, dissonance), the soft-knot pull, the per-column memo, the beam prune and
the termination are UNCHANGED -- the ownership split (design section 2): the
realiser owns horizontal identity, the joint solve owns cross-voice vertical
validity.

**Degeneracy (byte-identical).** With no schedule (functions=None, the default)
every contender realises as `lead` -- the unrestricted ThematicCost that delegates
to _voice_melodic_cost -- so the output is byte-identical. A new
`functions: list[str] | None` param is the F4b seam. The function_realisers <->
solver_pair import cycle is broken with a local import inside solve_episode_joint
(the realiser delegates the thematic cost back to _voice_melodic_cost here).

**Guard.** tests/joint_degeneracy_test.py pins the PRE-REWORK output (pitch_levels
per voice + total_cost) on four fixtures -- k=2 and k=3, chord tones, leading
tones, figure targets, soft-knot windows, register offsets -- captured from the
pre-F4a solve. The reworked solve reproduces them exactly. Falsifiable: any cost
term or wiring drift moves a golden. This is the design's mandated degeneracy
guard (section 3.5).

**Verification.** Adversarial 3-lens review (byte-identity / laws / correctness-
F4b): byte-identity CLEAN (DP/vetoes/pairwise/memo/beam/termination unchanged;
ThematicCost delegates with identical args; legals-from-domain preserve order;
finals consistent; lazy import breaks the cycle). Laws clean after ASCII-fixing one
en-dash and a stale `cands` type annotation (list->tuple from the domain). The
correctness lens flagged THREE latent F4b issues -- all documented as F4b tasks,
none an F4a bug. Existing joint_solver_test (coverage / parallel-free / forced-
parallel rejection) still green; F3 realiser tests still green; validate.py OK
(99 findings). Direct smokes only (no pytest suite run).

**Bob -> Chaz.** F4a changes no audible output (byte-identical), so nothing new to
audition. Chaz: the joint solve now consumes the F3 realiser contract (the
realisers are finally load-bearing) but every voice still pays the historic
per-voice melodic cost, because no schedule and no computed grids are active yet.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (engraved-.note;
SERENDA_MODEL_SNAPSHOT=1 ... cs_solver_model_snapshot_test.py) + the new
joint_degeneracy_test.py -> expect GREEN / byte-identical. The 7 cs_* reds are the
known #0102 baseline.

NEXT (F4b / F5, per the design dependency graph F5 precedes F4b turn-on):
(1) read merged onsets from contribution.grid (not the per-voice rhythm_grid) so
the computed heterogeneous grids (FD-10) take effect rather than being silently
dropped; (2) thread lead_material to follower realisers (FD-5; today they assert-
fail loudly without it); (3) the F2 live wiring (FormalPlan FunctionSchedule field,
phrase-grid sourcing, seed via SEED_FORM_FUNCTION_SALT); (4) re-run the tractability
spike. Consort output changes only at F4b -- needs the operator's slow guard + ear.
F5 (per-(voice,phrase) tessitura from the function table, section 3.6) feeds the
realisers and should precede the F4b turn-on.

## 2026-06-25 (22:25) — F3: contrapuntal-function realiser family (executor contract, byte-identical)

The EXECUTOR contract of the contrapuntal-function model is built on branch
s/cfunction (docs/Tier3_Design/contrapuntal_function_model.md section 3.4).
Additive and OFF the live render path -> byte-identical by construction.

**What.** New src/episode/function_realisers.py: VoiceContribution / DomainCell,
the RealiseRequest + realise() contract, the {function: realiser} registry
(A001/A003 dispatch, no if-chain over names), and _make_{lead,follower,walking,
filler}. constants.py gains WALKING_FUNCTION / FILLER_FUNCTION (FOUNDATION_
FUNCTIONS de-magic'd to reference them); functions.yaml gains walking/filler
`cost` profiles (A003).

**lead / follower.** ThematicCost DELEGATES to solver_pair._voice_melodic_cost
(A007 -- not re-derived) and calls it exactly as solve_episode_joint does today:
figure target honoured, anti-planing pull omitted, deg/pv_deg/pp_deg and the
per-position arrays indexed identically, finals mirrored. Proven term-for-term
over a swept input space (3456 points each) by tests/function_realisers_test.py.
lead and follower coincide in F3 except the follower's FD-5 lead_material
contract; they diverge in grid/tessitura at F4/F5 (FD-9: they unify at the
contributor altitude).

**walking / filler.** Dedicated cost SHAPES (section 3.4) from the YAML profile:
walking rewards a chord tone on every attack + directed stepwise motion; filler
minimises motion + completes the chord. Grids stay HOMOGENEOUS (shared grid);
the computed even-subdivision / sustained grids (FD-10) are F4. Magnitudes are
first-guess, ear-tuned in F6.

**Staging (Design P, matching F1/F2).** F3 builds and unit-tests the family but
does NOT rewire the live solve_episode_joint / solve_episode_pair / _find_path
bodies -- that wiring is F4, under the degeneracy guard, so all live-path surgery
is confined to one phase. Change set is only constants.py (+4/-1) + functions.yaml
(additive) + two new files; no engraving-layer file changed, so both byte-identity
guards are trivially unchanged.

**Tests (falsifiable).** Equivalence sweep (contour + figure forks) with a
harness-is-live check that feeds the sweep a wrong oracle and asserts it is
rejected; walking-prefers-chord-tones + static-penalty; filler-minimises-motion +
completes-chord; loader rejection fixtures (zero / negative / missing weight ->
raise); FD-5 lead_material contract (missing -> raise, present -> ok); registry
covers FUNCTIONS; unknown function rejected; determinism (A005).

**Verification.** Adversarial 4-lens review (byte-identity / laws / falsifiability
/ contract-F4-fit): clean after fixing one vacuous harness-is-live test (it now
genuinely rejects an off-by-one oracle). validate.py OK (99 findings). New module
+ test ASCII-clean (L019). Direct smoke green (follower/lead == _voice_melodic_cost
across 3456 pts each; walking/filler behaviour; all rejection fixtures).

**Bob -> Chaz.** F3 changes no audible output (byte-identical, off the live path),
so there is nothing new to audition; Bob hears the unchanged corpus. Chaz: the
realiser family is wired only into its own unit tests, not the render; the joint
solve still pays _voice_melodic_cost directly. The realisers are auditioned in F6
once F4 wires the schedule -> realiser -> merged-timeline solve.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (python -m pytest
tests/byte_identity_guard_test.py; SERENDA_MODEL_SNAPSHOT=1 python -m pytest
tests/cs_solver_model_snapshot_test.py) -> expect GREEN / byte-identical. The 7
cs_* reds are the known #0102 baseline, not a regression.

NEXT: F4 (executor, structural) -- rework solve_episode_joint to a merged-timeline
walk consuming K VoiceContributions (heterogeneous grids, FD-10) with a degeneracy
guard proving the homogeneous path bit-identical, PLUS the deferred F2 live wiring
(FormalPlan FunctionSchedule field, seed via SEED_FORM_FUNCTION_SALT).

## 2026-06-25 (20:52) — F1+F2: FunctionSchedule object + preference brain (planner side complete)

The PLANNER side of the contrapuntal-function model is complete on branch
s/cfunction (docs/Tier3_Design/contrapuntal_function_model.md). All additive
and off the live render path -> byte-identical by construction.

**F1 (commit 3a679d8) â€” the object.** FunctionSchedule (table[phrase][voice]
-> function) with universal invariants in __post_init__ (rectangular, known
functions, exactly one lead). FUNCTIONS vocabulary + data/texture/functions.yaml
(A003). default_function_schedule (lead+followers = today's assignment) +
validate_function_schedule (foundation present [consort-scoped] + no global
re-deal [FD-7 staggered handoff]). Reconciliation ruling: LeadSchedule
(entry-grid) and FunctionSchedule (phrase-grid) are bridged via lead_order(),
not merged; LeadSchedule untouched -> byte-identical.

**F2 (commit cf8226e) â€” the brain.** data/texture/function_preferences.yaml
(weighted rules + thresholds, A003). function_preferences.py: load + validate,
extract_phrase_signals (motion rate / harmony-static / tension band off the
plan) + entries_begin_map, and plan_function_schedule â€” a constrained Viterbi
over legal per-phrase states, transitions hard-filtered by the Â§3.2 staggered
rule, seed tiebreak (A005, salt 541). Verified by a direct smoke run: moving
harmony walks the bass, static fills it, an entry pulls the lead, a camping
lead hands off, foundation always held, deterministic per seed.

Scoping: F2 delivers the brain as pure unit-tested planner functions; the live
consort wiring (phrase-grid sourcing + the FormalPlan field) rides with F4
where the schedule is realised and the integrated result is guard-verified.

NEXT: F3 (executor) â€” the byte-identity-critical refactor of the episode
solver (_find_path -> _make_lead, _voice_melodic_cost -> _make_follower) plus
_make_walking/_make_filler. This is the high-risk structural stretch; the
byte-identity guards should be run on F0-F2 first.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (engraved-.note +
CP-SAT snapshot) â€” F0-F2 expect GREEN/byte-identical (no engraved-layer change).

## 2026-06-25 (20:24) — F0 prerequisites: voice_crossing topology scoping + consort re-render timbre (#0103, #0104)

Landed the two hard prerequisites (F0) for the contrapuntal-function model
(docs/Tier3_Design/contrapuntal_function_model.md), on branch s/cfunction
(external worktree). Both touch checker-severity / lab-render only â€” no
engraved-layer change, so both byte-identity guards are expected unchanged.

**F0.a â€” #0103 (commit da4fd46).** The voice-crossing check fired the
keyboard hand-identity rule (#0015) on every piece, flooding consort traces
with bogus warnings. Added Scoring.voice_bodies() as the single body-id
convention (hoisted the duplicated `body or name` out of voice_compass /
voice_planning_band via a shared _voices_by_body, A007); threaded voice_bodies
into check_piece -> _check_voice_crossing, which now visits shared-body pairs
only via _shared_body_pair_selector. voice_bodies=None (partial fixtures,
entry/CS pre-grid gates) keeps the historic all-pairs keyboard behaviour.
Driver passes scoring.voice_bodies(). Spec updated. Two falsifiable fixtures:
identical geometry, shared body still flagged, distinct bodies silent.

**F0.b â€” #0104 (commit 438564b).** The lab intensity-slider re-render
(rehumanise_wav) dropped the consort GM programs -> recorder consort played
back as harpsichord. build_humanise_sidecar now persists a "programs" field;
compose() computes the per-voice program map once and carries it into both the
base .mid and the sidecar (A007); programs_from_sidecar reads it back (coerces
str keys, None for old runs); rehumanise_wav threads it to _write_mid.
Humanisation guide updated. Three falsifiable fixtures compose the exact
reader->writer pair.

validate.py OK (99 findings). TESTS NEED RUNNING: runtests.cmd + both
byte-identity guards (python -m pytest tests/byte_identity_guard_test.py -q;
SERENDA_MODEL_SNAPSHOT=1 python -m pytest -k snapshot) â€” F0 expects both
GREEN/byte-identical (no engraved-layer change).

Next: F1 (FunctionSchedule object, inert) is unblocked.
## 2026-06-25 (23:43) — Sinfonia retargeted to flute/clarinet/bassoon wind trio

Retargeted the three-voice sinfonia forces from the alto/tenor/bass recorder
consort to a stepped flute/clarinet/bassoon wind trio, for the SINE / Berlin
Free Orchestra render path (recorders absent from the baroque libraries; a
same-register set such as flute/oboe/bassoon collides â€” three imitative voices
need stepped registers, TV-3 amended 2026-06-25).

- sinfonia.genre.yaml: forces [flute_concert, clarinet, bassoon]
- clarinet.yaml: new (middle voice, gm_program 71)
- flute_concert.yaml: compass [62,83] -> [60,91] (the B5 ceiling was
  unrealistically low and clipped the subject top, producing spurious range
  faults); gm_program 73
- bassoon.yaml: gm_program 70 (truthful audition)
- brief_resolver_test assertion -> winds; stale consort comment fixed;
  three_voice_texture.md TV-3 amendment

Pipeline: seeds 13/256 compose clean; seed 42 has 2 parallel octaves
(clarinet/bassoon overlap). Auditioned through SINE/BFO per-voice in Reaper.
PENDING (operator runs tests): sinfonia byte-identity goldens need regen
(SERENDA_REGEN_GOLDENS=1) since the composition changed, and the full suite
needs re-running. The flute compass change may touch any test asserting
[62,83].

## 2026-06-25 (19:03) — Queue drain Wave 4 — #0099 closed; #0098 deferred

ï»¿Parallel queue-drain, Wave 4 (final). Master had advanced under the drain to
1575083 (operator's contrapuntal-function doc + findings #0103/#0104 + the
updated worktree-prune SOP); #99 was rebased onto it cleanly and ff'd.

- #0099 (s/figtrade-density) CLOSED implemented. Bob ruled the figure-trade
  mid-span fast/slow contrast THIN, so it was the tuning case. The bass-led
  slow line was an arithmetic complement of the figure (total - figure +
  tension), so the harmony's mid-span tension peak floored it against the
  figure. Now it is arc-sized from the figure's own normalised intensity,
  capped below the figure. Bars 14-22 (seed 3331): slow now 6/4/4/4/3/3/4/5/4
  against figure 8/9/9/9/9/10/10/10/10 ? stays >=2 below every bar, breathes at
  ~0.4-0.5 mid-span (was 9/9 / 8/9 mud). 0 hard faults, no chatter/cross. A
  latent parallel-perfect sustain-leak in the walk guard was fixed at source in
  passing. Corpus byte-identical (figure-trading is opt-in/off).

- #0098 DEFERRED (stays open). The compass-fit re-span attempt regressed the
  canonical sinfonia_C_42 (0 -> 4 parallel_perfect, by reshaping the in-compass
  seed-42 subject) AND is slow (narrow recorder compass -> heavy generation
  retry, minute-scale composes). Held; WIP on s/subject-span-fit (behind master,
  unverified). A future pass should redo it least-intervention. Note added to
  the finding.

DRAIN TOTAL this session: closed #0096 #0097 #0100 #0095 #0065 #0080 #0101
#0081 #0063 #0099 (10); deferred #0098; filed #0102 (the prior #0092 drain left
11 two-voice CS tests red on master ? stale invertibility invariants +
un-regenerated cs_byte_identity goldens, needs an invertibility judgment).
Fixed a self-inflicted Wave-1 lab regression (anti_planing_pull MANUAL gap).
Full runtests.cmd still owed; expected red = the #0102 eleven (drain work is
otherwise green on targeted tests).

## 2026-06-25 (18:41) — Contrapuntal-function model design + findings #0103/#0104

Filed docs/Tier3_Design/contrapuntal_function_model.md â€” the function/role
layer of the Texture axis (the cure for the "correct but lifeless" consort).
Per-voice contrapuntal functions {lead, follower, walking, filler}, assigned
per phrase by a planner-side FunctionSchedule (generalises LeadSchedule),
realised by a registry of contributor-altitude `_make_*` realisers feeding a
merged-timeline joint solve. Decisions FD-1..FD-13 with rationale, high-level +
detailed design, and an F0..F6 implementation plan executable from cold.
Extends voice_instrument_model.md Â§2 (Texture).

Filed two defects found in the run-0038 investigation (operator: consort
sounded wrong in the lab):
- #0103 voice_crossing check is topology-blind â€” fires the keyboard
  "hand identity lost, #0015" rule on a consort, where register crossing is
  idiomatic. Hard prerequisite for the function build (handoff creates
  crossing). Warning-tier, so no gate/score impact today.
- #0104 lab rehumanise_wav drops the consort's GM programs â€” the
  intensity-slider mids render as harpsichord (prog 6) instead of recorder
  (prog 74); base .mid is correct. Audition unblocker.

Design + work-tracking only; no code change, so no pipeline/Bob-Chaz run.

## 2026-06-25 (18:13) — Queue drain Wave 3 — #0081 closed, #0063 wontfix, #0099 tuning, #0098 refining

ï»¿Parallel queue-drain, Wave 3 ? the Bob-ruling findings (operator delegated the
listening call to Bob this session).

- #0081 (high) CLOSED implemented. Both halves are on master (dropout =
  solve_episode_joint joint DP; floor = #0079) and #0100 cleared the residual
  cadence fourths. Bob audit of sinfonia_C_42: interior voice sounds in every
  bar 17-22 (3/3/7/4/6/6, was all-zero), bass sits under at midi 65-76 (was
  inverted at 71-79), 0 errors. Recorder-family "bass" floor is the chosen
  Forces, not a hole.
- #0063 (low) CLOSED wontfix. The named M0 clumsy tritone (full/seed42 bar 16
  C5->F#5) no longer reproduces ? current line is contained/stepwise. The cheap
  per-figure filter was already reverted as churn; the general realised-tritone
  class is the deferred Andante vocabulary horizon (CD-3), not a per-figure veto.
- #0099 (low) IN PROGRESS ? Bob ruled the mid-span fast/slow contrast THIN (the
  bass-led slow line touches 8-9 attacks against the figure's 8-9 mid-span,
  collapsing the trade's whole point; reproduces the finding's table exactly), so
  it is the tuning case not wontfix. Tuning launched on its own worker.
- #0098 (low) refinement in flight (held from Wave 2 for the seed-42 regression).

## 2026-06-25 (18:04) — Queue drain Wave 2 — #0080 + #0101 integrated; #0098 held; #0102 filed

ï»¿Parallel queue-drain, Wave 2. Bob-quality gate (not byte-identity). Three
workers ran off master on external worktrees; two integrated, one held.

INTEGRATED:
- #0080 (s/chordal-texture): the Phase-3c chordal homophony generator. A
  registry-dispatched `chordal` composition_model subclassing FigurationModel,
  a new chorale genre + brief. The continuo bass is frozen PRIOR context
  (OD-1); the upper voices are voice-led as a unit through the frozen-fold
  solve_episode_voice (the approach-A core), so all parallel/spacing/dissonance
  vetoes fire at source (D004/D010). 3b rhythm: bass holds the downbeat, chords
  answer just after, so no offset is shared by all voices. chorale_C_42: 0
  coincident_attack, 0 parallel_perfect, 0 spacing, veto clean. Falsifiable: a
  block-chord stamp must FAIL the parallel check. Existing corpus byte-identical.
- #0101 (s/archetype-knob): the lab Family knob now STEERS the subject for
  imitative genres (was provenance-only). On an explicit archetype pin, the
  kopfmotiv positional channel is biased per family ? scalar/triadic/compound by
  diatonic-profile classification, chromatic by activating the dormant
  head-gesture path, sequence by a NEW transposed-cell head constructor. The lab
  greys the control for figuration/periodic/variation. Determinism: fires ONLY on
  a pin, so the unpinned corpus is byte-identical (guard unchanged). Five pinned
  families now engrave five DISTINCT heads.

HELD (regression ? sent back to refine):
- #0098 (s/subject-span-fit): the compass-fit re-span fixes range faults on
  seeds 7/256 (8->0 each) BUT regresses the canonical sinfonia_C_42 from 0
  errors to 4 parallel_perfect ? its tighter line-span SOFT target reshapes even
  in-compass subjects (seed 42 fit already), squeezing the consort voices into
  parallels. Fails the same-or-better gate on the audition piece. Refinement:
  least-intervention ? leave in-compass subjects byte-identical, re-span only the
  genuinely-too-wide seeds, and do not manufacture parallels. Branch retained.

INTEGRATOR FIXES / DEBT FOUND:
- Fixed a Wave-1 regression: #0095's anti_planing_pull leaf had no MANUAL.md
  paragraph, so build_manifest threw and 9 lab_core tests failed on master.
  Documented the knob; lab_core green (24/24).
- Filed #0102: the earlier #0092 CS-suspension restore left 11 two-voice CS
  tests red on master (stale consonance/invertibility invariants +
  un-regenerated cs_byte_identity goldens). Pre-existing; not silently
  regenerated ? it needs an invertibility-invariant judgment (possibly ear).

Verification: all three workers' falsifiable tests pass on the merged tree
(#0080/#0101 + lab fix, 57 + 24); byte_identity goldens byte-identical to
master (no corpus change); sinfonia_C_42 0 errors; validate.py OK (97 findings).
Full runtests.cmd still owed before final, per standing preference.

## 2026-06-25 (16:38) — Queue drain Wave 1 — #0096/#0097/#0100/#0095/#0065 integrated

ï»¿Parallel queue-drain, Wave 1 of N. Operator ruling this session: the
acceptance gate is **Bob "same or better quality"**, not byte-identity
(byte-identity stays only as an informational tripwire); Bob makes the
listening calls. Four findings drained on four parallel external worktrees
off master, then integrated here.

- #0096 + #0097 (s/dead-bonus-constants): removed the dead OBLIQUE_MOTION_BONUS
  and SUSPENSION_CHAIN/INDIVIDUAL_BONUS constants + their sg_tunables entries;
  collapsed suspension docs to the single live cs_weights.yaml source (40/60);
  fixed rules.md, Tier4 spec, lab manifest+MANUAL drift. Output byte-identical.
- #0100 (s/r015-consort-fourths): the three unprepared strong-beat fourths in
  the sinfonia upper pair were decided by the consort cadence interior voice
  (render_middle.layer_interior_voice -> solver_path._find_path), not the CS
  solve. Added a cadence-zone hard veto of unprepared strong-beat dissonance
  vs a frozen neighbour + a consonant endpoint-knot pin. Sinfonia R015 errors
  3->0 (seeds 42/7/13), cadence 4-3 lean preserved.
- #0095 (s/contour-lock-independence): the follower shared the leader's attack
  grid AND contour direction below the knot layer. Added a figuration
  anti-planing channel + a dedicated solver pull + widened knot re-derivation,
  all gated on a co-aligned planing gap (D010 prevent) with a falsifiable
  planing detector. Seed-3331 hard fault 1->0; bar-12 organum broken.
- #0065 (s/affect-tempo-term): tempo_term:str|None on the affect (None
  first-class = unmarked, the honest invention default); term*metre*density
  -> bpm as a pure planner leaf (planner/tempo.py); engraved_tempo_marking
  builder. No musicxml writer exists yet (Tier4-spec only), so term display is
  delivered as the tested pure function, LilyPond explicitly out of scope.
  .note unchanged (tempo is MIDI/trace metadata), goldens untouched by it.

Integration: solver_path.py conflict (both episode branches added a kwarg)
resolved by keeping both (cadence_strong_consonance + anti_planing_targets,
orthogonal). Goldens regenerated from the COMBINED tree -- sinfonia_C_42 and
invention_C_42 moved; minuet/chaconne/prelude byte-identical. Combined
sinfonia_C_42: 3 errors -> 0, warnings 15 -> 14. All four branches'
falsifiable tests (30) pass on the merged tree; validate.py OK.

Full pytest suite (runtests.cmd) still needs an operator run before this is
final; flagged not run per standing preference.

## 2026-06-25 (14:54) — wt.cmd external-worktree helper

Built `wt.cmd` (`workflow/tools/wt.py` + `wt_test.py`): creates the
per-session EXTERNAL worktree the git model mandates -- branch `s/<topic>`
off `master`, checked out at the repo's sibling `serenda-wt/<topic>`.
Refuses a non-slug topic and a branch/path collision before touching git
(6 falsifiable unit tests green; collision guard smoke-tested live).
Discoverability pointers added to CLAUDE.md GIT and workflow/README.

Filed on branch `s/wt-helper`. Integration to `master` deferred: `master`
is currently checked out in the main worktree (contra CLAUDE.md "never
check it out"), so an ff would dirty the operator's tree. Once the main
checkout is moved to `maurice`, `git update-ref refs/heads/master
s/wt-helper` is the clean cheap ff.

## 2026-06-25 (14:22) — Parallel-session git model: master sole line, external worktrees, maurice decoupled

Reworked CLAUDE.md's GIT + Work Tracking conventions for safe parallel sessions (documentation only, no code change).

- master is the single shared integration line â€” never checked out, so advancing it is a race-free ref move; sessions ff/merge their branch into master only and retry on a race.
- Sessions work on s/<topic> branches in EXTERNAL worktrees under serenda-wt/ (a sibling of the repo, NEVER nested in serenda/). A nested worktree silently falls through to maurice's checkout if its .git gitfile breaks or a tool resolves a path against the repo root â€” the two data-leak incidents of the 2026-06-25 drain. External worktrees error out instead.
- maurice is decoupled: the operator's personal working branch, pulled from master (merge --ff-only master) at will, never synced by a session. Drops the old "ff master and maurice together" lockstep that raced the operator's live commits.
- Flat branch names (no X and X/y directory/file ref collisions). Slow checks (byte-identity guard ~13 min) run on-branch, then an atomic ff. Finding-id collisions across parallel branches are expected and renumbered by the integrator at merge.
- completed.md stays single-file (cleanup.py-managed); parallel head-conflicts resolve by keeping both blocks.

## 2026-06-25 (14:14) — File #0101 -- lab Family (archetype) knob is provenance-only

Diagnosed (operator-reported) that the lab "Family" dropdown changes no notes
for any genre. The control (index.html:135/304) sets brief["archetype"] -- the
SUBJECT melodic family -- but a whole-tree search for `.archetype` shows the
chosen value reaches only exordium_writer.py:758 (provenance YAML) and
subject_stats.py:178 (print). It never enters subject generation: search_kopfmotiv
scores diatonic interval tuples with no archetype term and `rng.shuffle`
(kopfmotiv.py:259) erases score bias from selection; the archetype-tagged
head-gesture vocabulary is admitted only when GESTURE_POOL_BIAS != 0 (the
wire-but-zeroed v8 default) and even then is never matched to brief.archetype.
For figuration/periodic/variation the model also hardcodes archetype_bias=
["scalar"].

Filed #0101 (medium, open) with the operator-chosen approach: (1) make an
explicit archetype pin steer kopfmotiv SELECTION via the positional channel
(byte-safe -- corpus does not pin, so guards stay green; pinned outputs are
ear-gated), and (2) grey the Family control for genres whose model ignores it.
Recorded the build's real gaps: the diatonic enumerator cannot express
chromatic, and sequence has no head-gesture entry and needs a new constructor --
so option 1 is an ear-gated generative build, not a wiring change. Engine work
queued, not done in this commit.

## 2026-06-25 (14:00) — Prelude figure-trading (#0072) + filed sinfonia dissonance (#0100)

#0072 prelude figure-trading integrated (default OFF, byte-identical across all genres; trading behind the figure_trading knob, ear-gated). Figure trades soprano<->bass across spans (BWV 856), parallel guards generalised to whichever voice leads, no crossing. Follow-up #0099 (mid-span density) filed, blocked on the #0072 ear verdict. Also filed #0100 (medium): 3 unprepared strong-beat fourths (R015 errors) #0092's CS-suspension work left in the 3-voice sinfonia (its gate audited only the 2-voice invention); #0079 took the sinfonia 60->3, these 3 are the residue.

## 2026-06-25 (13:41) — fix(tracer): .trace writes UTF-8, not ASCII

Symptom: lab run-0025 `compose()` aborted at its final step with
`UnicodeEncodeError: 'â€”' ... ordinal not in range(128)`. The `.note`
and `.mid` had already written successfully (driver.py:740 logged them);
only `tracer.write()` crashed.

Cause: `PipelineTracer.write` wrote the `.trace` with `encoding="ascii"`.
The trace aggregates free-form decision/fault messages from ~30
planner/renderer call sites (D003), many of which legitimately contain
em-dashes; a single non-ASCII character aborted the entire compose run.

Fix: `encoding="ascii"` -> `"utf-8"` in `src/tracer.py`. Canonical, not a
strip-the-char workaround: the `.trace` is human-readable diagnostic text,
and forbidding non-ASCII across every message site is whack-a-mole. The
byte-reproducibility guard (A005) lives on the `.note` score (CSV/numeric,
ASCII-safe by construction) â€” verified the other `encoding="ascii"`
read/write sites (`.note` parse in lab_core, templates, YAML) are
unaffected and left ASCII.

Test: `tests/tracer_test.py::check_write_accepts_non_ascii_message` writes
an em-dash decision line and asserts a UTF-8 round-trip. Falsifiable: under
the old `encoding="ascii"` it raised `UnicodeEncodeError`, the run-0025
repro.

No musical output changed (the engraved `.note`/`.mid` were already
correct), so no Bob/Chaz checkpoint applies.

## 2026-06-25 (13:35) — consort register floor reconciled onto #0092 (#0079)

Reconciled the already-built #0079 (consort register/octave selection made
compass-aware) onto the current mainline tip 373ac68, which already carries the
merged #0092 CS-suspension restore. #0079 was built on the pre-#0092 tip
af6e125; its source is disjoint from #0092's CS code and the joint-solver
memoize, so the 9 source files + test + 2 docs + finding applied clean by
checkout from drain-0079-consort-floor. The sinfonia goldens, however, are
changed by BOTH findings, so they were regenerated from the COMBINED code.

What landed:
- Source (consort register-selection only): Scoring.voice_planning_band()
  (per-body planning band â€” a keyboard's two hands share one body and keep the
  historic piece-wide union, byte-identical; a consort voice gets its own
  instrument's band); _pick_voice_octave / _anchor_octave_in_band least-breach
  octave choice; best_octave_shift_into_compass emit-time lift; the entry/
  episode/cadence renderers and entry_planner reach the instrument through the
  one planning-band method.
- Goldens regenerated from combined code (SERENDA_REGEN_GOLDENS=1, both
  byte_identity and cs_byte_identity guards). ONLY the 4 sinfonia goldens
  changed vs base (sinfonia_C_42, sinfonia_C_7, sinfonia_Em_42, sinfonia_G_7);
  invention/minuet/chaconne/prelude/fugue_2/full stayed byte-identical, proving
  #0079 touches only the consort and composes cleanly with #0092.
- Renumber: #0079's residual was filed 0097, but 0097 is taken on mainline
  (dead-suspension-bonus, from #0092). Re-filed as 0098 (open), id and the two
  cross-references in 0079's Resolution updated to #0098. No 0097 subject-span
  file exists.

Gate (briefs/sinfonia_probe.yaml, combined code), #0074 range faults:
  seed 42 -> 0  (pre-#0092 drain saw 2; #0092 reshuffled the C42 subject to one
                 that fits â€” strictly fewer, not more)
  seed 7  -> 8  (#0098 residual: #0092 changed seed 7's subject to a 29-semitone
                 line vs the 24-semitone alto compass; no octave shift can seat
                 a line wider than the instrument â€” #0079's choice is provably
                 least-breach; generator-side, owned by #0098)
  seed 13 -> 0  (narrow subject fits)
Bob: combined seed 42 sits each consort voice exactly on its instrument floor
(alto 65..88, tenor 60..83, bass 53..76 â€” three distinct registers, no
collapse, 0 range faults: the #0079 win) while the final PAC reifies a
suspension-4-3 and the inner/CS voices lean on strong beats (the #0092 win);
the two reconcile cleanly, no new clash. Seed 7's breaches are the wide-subject
residual, not a register collapse (voices still distinct).

Gates: byte_identity + cs_byte_identity guards 17 passed / 2 skipped (regen
funcs); tests/consort_register_floor_test.py 6 passed (falsifiable);
validate.py OK 93 findings (0079 implemented, 0098 open, no dup ids).
Branch drain-0079-reconciled; NOT merged. Gate renders in
output/gate/0079-consort-floor/.

## 2026-06-25 (13:01) — CS suspension + strong-beat-dissonance restored (#0092)

Restored the countersubject suspension reification + strong-beat-dissonance price so they fire in production (Bob-accepted). The reification was gated on len(fixed_voices)==1 but every live CS solve passes two fixed voices, so it was dead through compose(); generalised to suspend against the subject, lifted strong_beat_dissonance_penalty 0â†’25, added a selection-time bonus so the prepared suspension survives cross-rhythm selection. Invention/fugue/full/sinfonia CS goldens regenerated (deliberate); minuet/chaconne/prelude byte-identical. New model-snapshot case cs_two_voice_suspension; always-on #0094 gate green. Falsifiable fixture asserts the suspension appears in the engraved CS and vanishes when zeroed. Cascade: filed #0097.

## 2026-06-25 (12:42) — Lab: args.json logs the knob overrides (reproducible failed runs)

run-NNNN/args.json is the ONLY artifact a FAILED compose leaves on disk
(a failed run writes no run.json), but it omitted the knob `overrides`
-- so a run that died inside the pipeline could not be reproduced from
disk. This bit a real diagnosis: a failed invention/Freude run gave no
record of the notes_per_bar override that caused it.

Fix: extracted lab_core.compose_args() -- the complete, reproducible
record of a compose's inputs (brief, tempo_bpm, total_bars, AND
overrides) -- and run_compose now writes that to args.json. The
successful-run record (run.json) already carried overrides; this brings
args.json to parity so failed and successful runs are equally
reproducible. The audition path's _audition_args.json is left as-is: it
lives inside the shadow dir and is deleted with it (transient, not a
provenance artifact).

Falsifiable tests in tools/lab/lab_core_test.py: every setting present
(fails if overrides is dropped), and JSON round-trip preserves overrides
+ a None bar count. No musical output changed -> Bob/Chaz N/A.

## 2026-06-25 (12:27) — Lab: job polling no longer loses results (Unknown job)

Fixed the lab's `AssertionError: Unknown job: jN`. `serve._api_job`
DELETED a compose job the first time it was read as terminal
(done/error). When a poll's HTTP response was dropped -- which this
stdlib server is known to do (see the pythonw/stderr "Failed to fetch"
comments) -- the result was gone forever, and `pollJob`'s retries each
hit the deleted job and surfaced "Unknown job" instead of the real
compose outcome. So a perfectly valid brief (e.g. invention / freude,
notes_per_bar [6,9], both within the manifest slider ranges) could fail
in the UI even though the compose itself succeeded or carried a real
error.

Fix: polling is now idempotent. Terminal jobs are RETAINED after a read,
so a retried poll recovers the result. Memory is bounded by
_evict_terminal_jobs() at submit time (oldest-first, running jobs never
evicted, cap _JOB_RETENTION=32). All _jobs mutations now hold
_jobs_guard (insert+evict, and the worker's terminal write).

Falsifiable tests in tools/lab/serve_test.py: idempotent terminal read
(fails under the old pop-on-read), unknown-id still rejected, eviction
drops oldest / keeps running + newest, no-op under cap. No musical
output changed -> Bob/Chaz checkpoint N/A. Full src/ suite not run (this
is lab plumbing) -- run runtests.cmd to confirm.

## 2026-06-25 (12:25) — perf(episode): joint K-voice solver melodic-cost memo (sinfonia render_episode 6.9->5.4s)

Follow-up to the subject-search parallelization: the SINFONIA path was untouched
by it (the sinfonia's cost is 3-voice-specific). Composing a sinfonia is ~15-18s
per seed (the lab's 60s is a multi-seed sweep -- it composes seeds serially --
and/or a harder seed; audio render is fast, 0.9s).

Sinfonia per-seed breakdown: generate_pair ~7.3s (subject + CS1 + CS2 double
counterpoint, 248 CS solves, ALREADY 10.6x parallel via solve_pool -- near its
limit) + render_episode ~6.9s (the 3-voice JOINT episode DP, state space
domain^3) + plan ~1.7s.

SHIPPED @ f7c1b7f (master+maurice, byte-identical): solve_episode_joint -- the
K-voice lift of solve_episode_pair -- never got the pair's per-column melodic-
cost memo. Its product(*cands) walk recomputed each voice's _voice_melodic_cost
once per COMBINATION of the other voices' candidates (~domain^(K-1) times). Same
pure-function per-column memo keyed on a voice's own (pp, pv, cc). render_episode
sinfonia/C/42: 6.9 -> 5.4s; sinfonia .note byte-identical.

A per-voice degree lookup (deg_of) was tried and REVERTED -- _pl_to_degree was
not a measurable cost in the joint loop (render_episode unchanged at ~5.4s).

CEILING: generate_pair is parallel-bound (the invention's cross-candidate
restructuring over-solves; budget cuts roughen the music); the joint DP's
domain^3 iteration is irreducible without changing the music. A single sinfonia
won't drop much below ~14s. The real lever for a multi-seed SWEEP is composing
seeds in parallel (the lab currently serializes them on purpose, since each
compose already saturates the cores) -- a lab-level change, pending the
operator's actual workflow.

Bob: nothing new to hear -- byte-identical. Chaz: the joint memo above; same
#0020 deterministic-time invariant licenses it.

## 2026-06-25 (12:10) — Tooling: cleanup.py archives closed findings

Adapted `workflow/tools/cleanup.py` so its housekeeping pass also moves
every CLOSED finding (disposition != open) out of `workflow/findings/`
into `workflow/findings/archive/`, alongside the existing completed.md
trim. 82 of 91 findings archived; the live dir now holds only the 9 open.

The move is PHYSICAL only. `findings_lib.FindingStore` now reads both
`findings/` and `findings/archive/`, so #id references, id-uniqueness,
and blocked_by integrity are untouched: validate.py still reports
"OK: 91 findings valid" and todo.py the identical "8 ready, 1 blocked,
82 closed" before and after the move. Files are renamed (git sees R100,
bytes verbatim), never rewritten, so no EOL flip. Idempotent: a second
run moves nothing.

Falsifiable tests ship with rejection fixtures: cleanup_test.py (closed
move / open stay, cross-move blocked_by resolution, idempotency, refuse
a finding duplicated across both dirs) and findings_lib_test.py
(dual-read load + duplicate-id refusal). README layout + tools list
updated.

No musical output changed, so the Bob/Chaz checkpoint does not apply
(pure workflow tooling). Full src/ suite not run (it does not import
workflow/tools/) -- run runtests.cmd to confirm.

## 2026-06-25 (11:31) — Queue-drain Lane M — #0068 #0093 #0094 #0075 (cascade #0096)

Lane M of the queue-drain orchestration: four mechanical / byte-identical findings drained in parallel by worktree-isolated agents, integrated linearly onto `lanem` and fast-forwarded to master+maurice.

- **#0068** lab knob help â€” verified the MANUAL.md-derived implementation (already shipped at b50dd45) against the full contract: 4 falsifiable validators green and proven non-vacuous, 120/120 knob ids anchored, manifest.yaml prose fully retired. Closed.
- **#0093** Tier4 solver spec â€” re-synced docs/Tier4_Specs/subject_generator.md to solver.py/solver_seam.py (return is tuple[degrees, pitch_levels]; live ObjectiveWeights; new CounterpointWeights subsection; removed dead oblique_motion_bonus / ascending_bias / allow_suspensions). Cascade: filed #0096.
- **#0094** model-snapshot gate â€” made the CP-SAT order-gate default-on (removed the SERENDA_MODEL_SNAPSHOT=1 skip; regen now gated on SERENDA_REGEN_GOLDENS=1). New fixture re-orders a model and fails the DEFAULT suite (proven empirically by perturbing solver.py).
- **#0075** playability residual â€” wired the viol/violin string-reach geometry consumer (combinable/max_position/finger_reach/max_gap) and the per-actuator max_leap consumer; effective leap ceiling = min(physical, stylistic), confirmed against playability.md Â§10. Fixtures reject an unreachable double-stop and a per-actuator leap breach. Docs Â§7/Â§9/Â§10 + voice_instrument_model.md Â§5 updated.

Byte-identity: all four leave the engraved .note corpus unchanged (byte_identity_guard 35 passed incl. sinfonia consort). Cascade finding #0096 (dead OBLIQUE_MOTION_BONUS constant, src/subject_generator) filed open.

## 2026-06-25 (11:04) — compose perf: parallelize subject continuation search (~3x on hard seeds)

The invention compose (v1_freude_c, seed 3331, 30 bars) ran ~38s; ~90% was
generate_pair and within that the SUBJECT continuation search
(continuation.search_continuations) solved its fort/kad candidates in a SERIAL
python loop -- ~32s of 65 fort + 109 kad CP-SAT solves -- while the
countersubject search was already parallel.

SHIPPED @ a0dc14b (master+maurice, byte-identical): each candidate is an
independent num_workers=1 deterministic-time solve (#0020), so a split's ~8-18
forts (then each feasible fort's first two kads) now solve on a shared pool
(subject_generator.solve_pool.solve_batch), replaying the dedup / per-stratum /
kad-attempt selection in the original order so the rng (split shuffles, then the
consumer's _try_candidate draws) is untouched. The countersubject pool was
folded into solve_pool too (one bounded pool; the two searches never overlap --
the generator is paused at each yield while the per-candidate CS search runs).
invention/3331: ~38s -> ~12s, byte-identical (invention 42/3331 + full + the
generated pair all unchanged).

NEGATIVE RESULTS (operator waived byte-identity, "pedal to the metal", A005 held
throughout):
- Cross-split BATCHING (pull split-jobs in growing parallel batches, eager
  shuffle consumption): deterministic and a valid different subject, but it
  OVER-SOLVES -- it eagerly solves km-candidates the lazy within-split search
  skips (137 forts vs 65, 236 kads vs 114), and the parallelism does not pay for
  the extra work. 15.5s > 12s. Reverted. The lazy-per-split + parallel-within-
  split structure is the sweet spot.
- Budget HALVING (SOLVER 800->400, CS 200->100): only ~2s (12.3 -> 10.1s) --
  most solves finish before the budget, so only the budget-bound ones shorten --
  while warnings rose (3331 4->6, 42 3->8: measurably rougher counterpoint).
  Poor trade; reverted.

CEILING: the residual ~12s is ~90% subject+CS pair generation, already 6.5x
parallel; it is an inherently serial, thorough search (303 solves/pair). Further
speed needs a real quality sacrifice for little gain.

Bob (perceptual): nothing new to hear -- the shipped change is byte-identical;
every invention renders exactly as before.

Chaz (architectural): the shipped change is the within-split fan-out above; the
load-bearing invariant is #0020's deterministic-time budget, which makes each
solve a pure function of its model and licenses the concurrency. Batching and
budget cuts were measured and rejected for the reasons logged.

## 2026-06-25 (01:32) — compose performance: 4.6x byte-identical (CS solves parallel + episode-DP memo + checker O(n^2)->O(n))

Single compose (full/C/42) cut from ~48s to ~10.5s (4.6x), byte-identical
throughout: 12 byte-identity goldens (invention/fugue_2/sinfonia across
seeds/keys) pass, 65 episode/joint solver unit tests pass, and seeds 42/13/3331
md5-match the pre-change .note at every step. Profiled-then-attacked, all
changes semantics-preserving (no solver budget or candidate-count touched).

ROOT CAUSE 1 (72% of compose) -- countersubject._solve_best_cs_safe solved its
~150 CS rhythm candidates in a SEQUENTIAL python loop. Each candidate is an
independent num_workers=1, deterministic-time CP-SAT solve (#0020), so its
incumbent is invariant to concurrent load. They now fan out across a single
process-wide bounded ThreadPoolExecutor (_shared_cs_pool, cpu_count workers);
the accept/score/early-exit selection replays IN ORDER over the solved
candidates, so the chosen CS is unchanged. The CS solve is ~97% GIL-released
C++, so threads give near-linear speedup. generate_pair 33.6s -> 4.5s.

ROOT CAUSE 2 -- episode.solver_pair.solve_episode_pair recomputed each pure
per-voice melodic cost (and motion/spacing/crossing) once per UNRELATED
counter-voice candidate in the nested state x l_c x f_c walk. Per-column memos
keyed on each cost's real inputs return the identical float at the identical
accumulation point: _voice_melodic_cost calls 1.96M -> 29.5k. Plus a
precomputed pl->degree map (kills 3.58M _pl_to_degree calls). render_episode
7.4s -> 3.2s.

ROOT CAUSE 3 -- checker._pair_common_offsets / _verticals_for_pair did a
per-offset linear _note_sounding_at scan (and redundantly twice), O(n^2) with
Fraction compares. A monotonic-pointer merge walk (_sounding_walk) over the
sorted attacks makes it O(n). The realisation-gate candidate grid in
_build_entry calls check_piece hundreds of times: plan 5.4s -> 1.6s, final
check 0.6s -> 0.1s.

NEGATIVE RESULT -- speculative ATTEMPT parallelism (PAIR_ATTEMPT_WORKERS>1) on
top of the shared CS pool regressed >15x at W=8: each extra attempt drags its
whole GIL-bound CS selection (a check_piece per kept candidate) into GIL
contention + core oversubscription. Kept W=1; one attempt already saturates the
pool. compose_cli divides cores across processes (SERENDA_CS_SOLVE_WORKERS) so
multi-seed batches don't oversubscribe.

CEILING -- the residual ~10.5s is serial CP-SAT subject solves (~2.2s, can't
overlap without the W>1 disaster) + the seam-chained episode DP (~3.2s,
beam_width=500 is output-bearing). A literal 10x OVERALL needs output-changing
solver-budget / candidate-cap cuts -- ear-gated, not autonomous.

Bob (perceptual): nothing new to hear -- every guard input and test seed is
byte-for-byte the prior .note. This is behind the engraving boundary; the music
is untouched by construction.

Chaz (architectural): the change is the four root causes above. The load-bearing
invariant is #0020's deterministic-time budget: it makes each CP-SAT solve a
pure function of its model, independent of the machine, which is the licence to
solve them concurrently byte-identically. The memos and the O(n) checker walk
are pure-function caching / algorithmic, no contract moved.

