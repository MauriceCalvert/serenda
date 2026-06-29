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
- **Status (2026-06-29): BUILT, EAR PENDING.** First cut: the opening bar STATES the head's
  interval shape (passing-tone rule keeps it bass-safe), inner bars walk the seed-drawn arch to a
  cadential chord tone, the inherited consonant bass follows. Fault-clean across a 7-seed x 5-key
  sweep at the 8-bar-half scale (`total_bars=20`); the one residue is a chromatic-head fourth at
  the degenerate 2-bar-span scale (`total_bars=8`) — gap G2, stage-3 bass work. `tests/
  melody_core_test.py` ships the E004 matrix (all green, negatives reject). Auditions rendered to
  `D:/Downloads/serenda_melody_core` (seeds 1/2/5/13/42/3331, all four head types). **Documented
  stage-1 ear levers** (inside the frozen interfaces): pervade the head idiom through inner bars
  (not only bar 0); use sparser, longer-range goals so the line travels across bars; couple the
  rhythm plane to the head's rhythm. NOT merged — awaiting the operator's audition (decision E2).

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
