# Completed

## 2026-06-11 (23:00) V1.4 M1: #0017 contour-lock decoupling (the planing fix)

v1_4_plan ratified (all seven ODs ruled in chat; OD-2 weight values
still awaiting the lab audition) and M1 executed: the unison-knot
frame shift is replaced by `_decouple_locked_knots` — constant-offset
contour locks (not just unison) re-derive their knots from the
HarmonicGrid slot's root/third on the follower's own side of the
leader, octave classes excluded, tiered relaxation, strong-beat mask
thinning when the lock persists; shared by all three follower paths
via `_prepare_follower`. Seed 7 bars 14-16 planing gone (varied
intervals, contrary motion); batch errors unchanged (2/1/3/1/1);
suite 377 green; #0017 implemented. New fixture file
tests/episode_renderer_test.py includes the falsifying
constant-offset case the old code passed through.

## 2026-06-11 (21:45) V1.3 FORM VARIETY + SPELLING COORDINATION: items 1-11 executed, batch output/v1_3

v1_3_plan ratified across the session's rulings (OD-1 tier 1, OD-2
max(1,bars//10), OD-3 suppress, OD-4 planner+checker, D012 package
agree, D013 gate option B, #0016 must fix, minor DC resolve) and
executed in seven milestones:
- N1 D012 severity tiers (PieceFault.severity; criterion-2 gate =
  errors only) + R015 pedal exemption amending laws.md; compose_cli
  dashboard splits errors/warns.
- N2 spell_lines: coordinated chromatic spelling across all of a
  section's voices (raise yields to a sounding natural, aug2 cascade)
  in episodes/entries/cadences/exordium; entry-bar grid slots from
  the sounding lead line (#0014 implemented — the C_13 17-18 and Am
  bar-4 false relations are gone).
- N3 cross_relation + voice_crossing fault classes (warning tier,
  mutation fixtures, crossing_exempt for inverted-register entries);
  pl_anchored_octaves anchor clamp (+/-7 st of the voice register);
  gate prefers fewest warnings (#0015 implemented — Am_2026 voice 1
  max D6 -> D5, duet restored).
- N4 seed-aware form (bars from genre range, arrival jitter +/-2,
  journey route selection; tier-2 knobs wired frozen), cadence
  budget with passing-modulation demotion, minor DC row, and the
  organum break (unison-knot frame shift + soft leader-aware
  fallbacks; seed 42: 9 -> 2 errors).
- N5 fugue_2 plans and renders (#0016 implemented; fifth-answer pl
  normalisation; first fugues a 2 ever composed).
- N6 D013 pair gate relocated verbatim into generate() (ruling B;
  byte-identical pipeline verified by hash; driver helpers deleted).
- N7 batch output/v1_3 (same five seeds): plans DIFFER (bars
  32/32/33/30/31, distinct cadence geometry), zero cross_relation /
  voice_crossing / unwarranted_chromatic, 8 errors total (v1_2: 65
  undifferentiated), deterministic. Bob->Chaz addendum in
  workflow/bob_chaz_v1_batch.md. Suite: 370 passed.

AWAITING FOURTH LISTENING (criterion 5): output/v1_3/*.mid vs
output/v1_2. Residual error classes: #0008 class 1 (exordium range
squeak) and class 5 (cadence-seam parallels).

## 2026-06-11 (21:30) SÉRENDA LAB: subject audition tab + sg calibration migration

Operator-chosen design (1B/2B/3A) executed in two commits alongside
the running v1.3 session:

- **sg_tunables migration (commit 2fb2198):** the subject generator's
  guesswork calibration (objective weights, kopfmotiv selection and
  character thresholds, span limits, suspension weights, scorer weight
  vectors) moved from Python literals to `data/rules/sg_tunables.yaml`
  with identical values. Acceptance gate: seeds 42/7 byte-identical
  .note at HEAD before/after; 141 sg+scorer tests green. The driver's
  `max_line_span_diatonic` deliberately NOT migrated — v1.3 item 11
  relocates the D013 gate; migrate after.
- **Subjects tab (this commit):** `subject_runner.py` generates raw
  per-seed candidates in a shadow with scorer breakdown, driver pair-
  gate verdict, and statement-alignment playback; candidates can be
  saved to `tools/lab/subjects/*.subject.yaml` with full provenance
  (brief + seed + knob overrides + hashed pair payload). "verify"
  replays generation and hash-compares (loud drift warning); "compose
  piece" replays the inputs through the normal pipeline (gate-clean
  candidates are exactly the pair attempt 0 of a compose selects).
  Lab knob group "subject generator" exposes the migrated YAML.
- Shadow builds are now per-run unique dirs with age-gated sweeping
  (a shared dir raced concurrent lab server processes and the live
  tree's own activity).
- Verified end-to-end in the browser: generate -> save -> verify
  (match) -> compose-from-subject; full pytest 365 green; 14 lab
  checks. NOTE for lab users: restart `server.cmd` to pick this up.

## 2026-06-11 (18:30) SÉRENDA LAB: browser knob UI over the pipeline (tools/lab)

Operator-requested knob-twiddling UI, built alongside (and isolated
from) the v1.2 work, committed after v1.2 closed:

- `tools/lab/serve.py` (stdlib HTTP, port 8765; operator launcher
  `server.cmd`), `lab_core.py`, `shadow_runner.py`, `manifest.yaml`,
  `static/index.html`; tests in `tests/lab_core_test.py` (10 checks).
- Composes run in a shadow copy of src/+tools/+data/ under the
  gitignored `output/lab/_shadow/`; knob overrides
  (`<file>::<dotted.path>`) are patched into the shadow YAMLs only —
  the live tree is never written and the v8 freeze is untouched.
- Manifest-curated knobs (solver, CS weights, affect, rhythm-transform
  weights, draggable tension curves) + auto-scan of remaining numeric
  leaves ("show all"); v1.2's new `suspension_zone_onset` /
  `suspension_chain_reward` appeared via the scan with no lab change.
- Runs persist to `output/lab/run-NNNN/` (run.json: brief + overrides
  + scores + faults); UI: piano roll, GM keyboard soundfont playback
  (harpsichord default) with offline synth fallback, A/B pinned-run
  toggle, knob diff, presets.
- Pipeline note: `rewards.yaml`, `soft_constraints.yaml`,
  `hard_constraints.yaml`, `treatments.yaml` are POC legacy (not read
  by src/) and are deliberately absent from the manifest.
- Filed #0016 (high): fugue_2 genre asserts in formal planning for
  every brief/seed (two failure modes, table in the finding) —
  pre-existing, verified unchanged by v1.2.

Next (operator-approved design, not yet built): subject-generator
knobs via shadow-patched sg_constants, subject audition tab with seed
strips, save/picker for subjects (subject_yaml round-trip exists);
post-v1.2 src/ items: migrate sg constants to YAML, `subject_file`
brief field for true subject injection.

## 2026-06-11 (16:00) V1.2 FUNCTIONAL HARMONY + RHETORIC: Phase H/R executed, batch 3 C major + 2 A minor

v1_2_plan ratified in chat (OD-1 = B2 function-warranted
chromaticism, OD-2 = harpsichord program, batch = 3 C + 2 Am) and
executed across seven milestone commits:
1. M1 ratification record + GM harpsichord program in _write_mid.
2. M2 HarmonicGrid planner stage (per-bar T/PD/D slots, half-bar
   PD|D cadence approach acceleration, dominant-prep overrides with
   V/V at the final close; data/harmony/functions.yaml; L2h trace;
   spec docs/Tier4_Specs/harmonic_grid.md).
3. M3 grid consumption: episode solver chord context from slots
   (replaces per-repetition transposed numerals); chromatic spelling
   (spell_line) at Note construction in episodes/entries/cadences/
   exordium. THREE minor-mode defects found by the first Am compose,
   fixed in-commit: #0010 fragmentation CS rep overlap, #0011
   inversion register crash, #0012 minor journeys spelling tonic
   areas in the parallel MAJOR.
4. M4 grid-aware checker (unwarranted_chromatic + mutation fixtures)
   and the L007/L010 amendment in laws.md; the new check immediately
   caught #0013: every v1/v1_1 batch rendered its Am-area episodes
   in A MAJOR (global mode used with local key roots) — fixed; plus
   a spell_line pass-2 false positive in major keys.
5. M5 dominant preparation realised: peroration entry shifted 2 bars
   early (episode gap -> prep zone), bass dominant pedal under the
   moving upper voice (role swap when the bass led), free-tail knots
   snapped to the grid chord (root in the bass) at phrase joints.
6. M6 Phase R: HC1 suspension license zone-gated pre-cadentially
   (kills mid-phrase syncopation) + 7-6 chain reward; CS suspension
   weights off zero (chain 60 / individual 40 — designed #0003
   calibration, CS lines change, subject stays frozen v8); entrance
   anacrusis as placement data (genre anacrusis: 1/8; subject lines
   delay+shorten their first note; half-breath on short openings).
   NOTE: item 6 was realised at the PLACEMENT layer, not inside
   km_rhythm_templates.yaml — the architecture pins statements to
   bar starts, so the upbeat is placement; flagged for operator
   review.
7. M7 batch output/v1_2: invention_C_{42,7,13} (Freude) +
   invention_Am_{99,2026} (Klage). Deterministic (re-run hash-equal
   .note and .mid). Faults 65 total (C 52 / Am 13), zero
   unwarranted_chromatic; pedal-fourth (cadential 6-4) flags left
   for the D012/criterion-2 discussion. Bob->Chaz addendum in
   workflow/bob_chaz_v1_batch.md. Suite: 354 passed.

AWAITING THIRD LISTENING (criterion 5): output/v1_2/*.mid — first
batch with harpsichord program, minor keys, leading tones, prepared
closes, and entrance breaths.

## 2026-06-11 V1.1-TENSION-PASS: suspension engine, treatments, tension consumers, DC (items 1-4)

Operator calibration verdict on v1: correct but boring — missing
surprise and tension. v1_1_plan.md ratified (items 1-4 now, item 5 =
HarmonicGrid reminder for the next phase). Executed:
1. Suspension engine: the episode solver's HC1 license (repeat
   admitted only into a strong-beat dissonance, next move forced down
   a step; the long-dead suspension_reward in solver_config.yaml is
   now reachable) + episode_renderer._tie_suspensions notates the
   licensed pairs as ties; CS solver suspension terms implemented
   wire-but-zeroed (#0003 implemented; data/rules/cs_weights.yaml,
   model untouched at zero weights, sg suite byte-identical-green).
2. Entry treatments re-enabled behind the realisation gate (#0009
   implemented): table proposes, _build_entry admits only fault-free
   renders, statement fallback logged. v1.1 batch shows stretto
   entries at bars 22/27 and inversions at 13/17 across the batch.
3. Tension consumers: select_transform tension preference
   (dense/calm thresholds), fragmentation acceleration at tension >=
   0.6, PAC template selection by tension (cadenza_doppia
   intermediate, cadenza_trillata final; CadenceSpec.template carries
   the choice; latent missing-metre bug in the episode planner's
   reduction loop fixed in passing).
4. cadence_type_for DC row: major-key arrival at tension >= 0.75
   resolves deceptively — fires at bar 26 in all five batch pieces.
Batch: output/v1_1 (same five seeds; v1 batch left in output/v1 for
A/B listening). Faults 44 -> 65 (anticipated in the plan's fault-risk
note; concentrated at the new devices' seams — #0008 backlog).
Specs updated in-commit (cadence_planner, entry_planner,
episode_solver, rhythm_transform). Bob->Chaz addendum in
workflow/bob_chaz_v1_batch.md. Suite: 317 passed. AWAITING SECOND
LISTENING: output/v1_1/invention_C_{42,7,13,99,2026}.mid vs output/v1.

