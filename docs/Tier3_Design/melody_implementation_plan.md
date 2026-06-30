# melody_implementation_plan — gated build

Build order with explicit **gates**: a stage does not start until the prior gate passes.
Every stage is tests-first (E003), ships the 4-test matrix (E004), preserves byte-identity when
the constant is OFF, and is one auditionable change per commit. Design in
[melody_design](melody_design.md); method in [melody_debugging](melody_debugging.md).

## Gate definition

Each gate has a **technical** half (automated, must be green: tests + byte-identity guard +
lawcheck on the diff) and, where the change is perceptual, a **musical** half (operator ear
audition of the rendered `.mid` in `D:/Downloads`). **Both halves must pass to proceed.**
Claude does not run the suite — it flags `runtests.cmd` and renders the `.mid`; the operator
runs/auditions. Nothing merges until the ear half passes (ear-gated changes stay on the branch).

## Stage 0 — scaffolding (no musical change)

- **Build:** the `PERIODIC_USE_MELODY_CORE` constant (default `False`); the lazy-imported branch
  in `periodic.render_body`; an empty `src/figuration/melody_core/` package skeleton; the module
  decomposition stubs (melody_core/head/skeleton/rhythm/fill) with frozen interfaces from
  melody_design section 3.
- **Tests-first:** a test asserting that with the constant `False`, `minuet_C_42` is byte-identical
  (reuse the existing byte-identity guard); a test asserting the constant flips the code path.
- **Gate (technical only):** byte-identity guard green with constant OFF; lawcheck green on the diff
  (new modules obey M008/L-laws). No ear gate (no musical change yet).
- **Status (2026-06-29): BUILT.** Constant `PERIODIC_USE_MELODY_CORE` (env-overridable, default
  `False`); head fields on `GaitVariant`; planner head-draw + lazy render branch in `periodic.py`;
  six-module `melody_core/` package. All four byte-identity goldens re-render byte-for-byte OFF;
  the cheap-tier lawcheck is clean on the new modules and M008 holds (largest module 45 logical
  stmts). Three E002 interface refinements recorded in melody_design.md section 3.1. Pending the
  operator's `runtests.cmd` + the M008/A009 lawcheck tiers (not yet built).

## Stage 1 — the 8-bar binary half melody core

- **Scope:** a single 8-bar binary half (decision C5). One head, one arch, one cadence.
- **Build:** `choose_head` (3/4 filter, non-empty assert), `goal_skeleton` (peak + cadence),
  `rhythm_plane`, `fill_line`, wired through `render_melody_core` to the inherited bass + spell.
- **Tests-first (the E004 matrix):**
  - *positive technical:* a generated 8-bar half has all degrees in 1-7, strong-beat chord tones,
    notes within compass, and is deterministic per seed (same seed -> identical notes).
  - *negative technical:* an empty 3/4 gesture pool / a malformed grid is **rejected** (assert),
    not silently filled.
  - *positive musical:* the line has an arch (a peak near `peak_fraction`) and lands on the
    cadential degree at the cadence bar.
  - *negative musical:* a drone / a directionless flat line / a palindrome is **rejected** by the
    D006 asymmetry + arch checks (the operationalised "bad melody").
- **Gate:** technical green **and** operator ear-approves the rendered 8-bar `.mid`. Iterate the
  heuristics (head choice, goal placement, fill idiom) by ear inside the frozen interfaces (E001)
  until "nice". Do not proceed to stage 2 until the 8 bars sing.
- **Status (2026-06-30): BUILT, EAR-APPROVED (committed `9c51b28`).** The head now PERVADES every
  bar — `fill_line` sequences the head's interval shape from each bar's arch anchor (passing-tone
  rule keeps it bass-safe), the final bar settling toward its cadential goal with the gait walk; the
  inherited consonant bass follows. The three documented stage-1 ear levers were all built into this
  commit: the head pervades inner bars (not only bar 0); the rhythm plane couples to a seed-drawn
  density; and the line is seated by register UP FRONT rather than wandering. The degenerate
  chromatic-head residue is gone — chromatic heads are skipped at draw time and `melody_head.
  _HEAD_REACH_CAP=5` excludes octave-lurch heads, so every head is born in compass by gesture
  SELECTION. `tests/melody_core_test.py` ships the E004 matrix plus a falsifiable test per knob
  (18 tests). Auditions rendered to `D:/Downloads/serenda_melody_core`. Operator-approved by ear.

## Stage 2 — extend to ~25 bars (full binary)

- **Scope:** scale `total_bars` to a full minuet (~25 bars across the binary halves with the
  medial cadence + return). The spine gives large-scale direction; the core must give
  **phrase-level** direction across the span.
- **Build:** per-phrase goal skeletons; the implied-harmonic-journey shaping (cello-suite model,
  decision C1); reprise handling is already in the model.
- **Tests-first:** the matrix at 25-bar scale — direction holds across phrases (peak per phrase,
  cadence per phrase); negative-musical = a 25-bar line that flatlines after bar 4 is rejected.
- **Gate:** technical green **and** ear-approval that the 25-bar arc holds direction (no noodling
  after the opening — the failure mode the goal-skeleton design exists to prevent). Optional:
  the #0118 batch ruler as a distributional check once its Deliverable 1 is built (decision C7).
- **Status (2026-06-30): BUILT, EAR-APPROVED (committed `9c51b28`).** Large-scale direction is now
  a planner-laid GLOBAL contour: `plan_register_trajectory` (in `melody_skeleton`) lays per-bar
  register targets across the WHOLE piece up front (`GaitVariant.register_targets` / `bass_targets`,
  the melody twinned by the bass), tracing one of `GAIT_CONTOURS` (arch/rising/falling/valley);
  `build_frame` seats each bar's chord root at the octave nearest its planned target, so a
  rising/falling piece net-displaces instead of returning to a fixed centre. Five seed-drawn variety
  knobs landed, each with a falsifiable test in `tests/melody_core_test.py`: **contour** (the global
  trajectory shape), **register** (`GAIT_REGISTER_OFFSETS` shift the trajectory CENTRE, with the
  contour swing bounded to `_CONTOUR_AMPLITUDE_FRAC=1/3` of the band so register has room),
  **harmony** (five `GAIT_PROGRESSION_CYCLES`), **density** (`GaitVariant.density` over the wider
  `GAIT_MELODY_CORE_COUNT_RANGE`, sparse↔busy), **cadence** (seeded medial type/tells). A real
  **binary key shift** also landed: `plan_spine` (gated) gives the core the full I→V ‖ V→I motion —
  the development half OPENS in the dominant and returns to the tonic before the final, so the 2nd
  half is genuinely in V (the legacy gait keeps the 3-waypoint journey, dominant only at the medial).

## Stage 3 — the adapting bass

- **Scope:** validate and, if needed, **tune** the inherited `_gait_bass_pos` against the new
  gesture-driven melodies (gap G2). The bass already adapts (melody-first -> consonant bass);
  this stage confirms it adapts *well* to wider-leap, gesture-shaped lines, and gives the bass
  its own line-character rather than dull root-doubling.
- **Build:** only bass-derivation tuning (no new engine); reuse the follower-cost machinery.
- **Tests-first:** matrix on the two-voice result — no parallel perfects / consonance invariant
  (positive/negative technical); the bass has melodic motion, not static roots (positive/negative
  musical: reject an all-root-doubling bass under a moving melody).
- **Gate:** technical green **and** ear-approval of the two-voice minuet.

## Cross-cutting discipline

- **E001:** the interfaces (melody_design section 3) are frozen before stage 0; only the
  heuristics inside them are tuned by ear.
- **E006:** a WCGW note precedes each stage's build (scaled to its blast radius).
- **Determinism:** every commit keeps the constant-OFF path byte-identical; the byte-identity
  guard runs each commit.
- **Commits:** one auditionable change per commit (cheap bisection against the guard); render the
  `.mid` to `D:/Downloads`; do not merge an ear-gated change until the operator auditions.
- **Close-out:** the whole body integrates via worktree -> ff master -> maurice-follows when the
  operator says commit (decision E1).
