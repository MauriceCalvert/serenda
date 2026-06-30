# melody_decisions — the decision ledger (session 2026-06-29)

Authoritative record of everything decided in the back-to-basics session. Each entry:
the decision, who made it (OP = operator ruling; PR = proposed by Claude, operator-approved),
and the rationale. Companion docs: [melody_core](melody_core.md) (intent),
[melody_design](melody_design.md), [melody_implementation_plan](melody_implementation_plan.md),
[melody_checker_design](melody_checker_design.md), [melody_debugging](melody_debugging.md).

## A. Project direction

- **A1 (OP)** `v1_7_plan.md` archived to `workflow/archive/plans/`. "Go back to basics."
- **A2 (OP)** The stale SessionStart hook in `.claude/settings.json` (it still loaded
  `v1_6_plan.md`) is removed by the operator himself — the auto-mode classifier blocks
  Claude editing that file.
- **A3 (pending)** CLAUDE.md still mandates the now-archived v1_7 plan; reword once the
  new plan's shape settles.
- **A4 (OP)** Build a NEW, simpler generator FROM SCRATCH. The current ~11.8k-LOC
  `src/subject_generator/` is **inspiration only**.
- **A5 (OP)** Paradigm: **not** learn-from-Bach as a statistical/ML sampler (ruled out by
  the operator's ~2-year corpus-learning postmortem). Use **corpus-as-vocabulary**
  (curated Bach head-gestures) + **goal-directed construction**. Operator chose the
  curated from-composer gesture vocabulary.

## B. Architecture

- **B1 (PR)** **Continue in serenda; carve a clean room** — do not greenfield. Verified:
  the engrave + `.mid` + humanisation + render-mix stack is generic below
  `model.render_body()` (consumes `list[Note]`, no `pair` access); all countersubject
  coupling sits in the fugue planners (`entry_planner`, `episode_planner`). The hard,
  unsolved problem is musical, not infrastructural; greenfield would rebuild the working
  part and dodge the melody problem.
- **B2 (OP)** Walk before run; the **fugue stays reachable** (it is the run, deferred).
  Door-open rule: **voice-agnostic roles (D011)** — the melody core's contract is
  "a line over a harmonic grid toward a goal skeleton," so the same core later feeds a
  fugue subject. Deferred-not-deleted: `answer_generator` (real/tonal), imitative entry
  scheduling. Caution: leave doors open, don't build corridors (no fugue machinery now).
- **B3 (OP)** The build is a melody-led, homophonic conception (soprano + supporting
  bass), not co-equal imitation.

## C. The staged walk

- **C1 (OP)** Stage 1: a nice short melodic idea. Stage 2: ~25 bars of nice melody that
  **implies a coherent harmonic journey** (cello-suite model, not harmony-blind monophony).
  Stage 3: a bass that **adapts** to the soprano.
- **C2 (PR)** It is really **two generators, not three** (the subject = the soprano's
  opening); harmony is the **shared spine** threaded through both voices.
- **C3 (OP)** **Starting form = periodic (minuet/dance), NOT imitative.** Ear record:
  serenda nails melody-led homophony (figuration/periodic/variation all ear-approved) and
  fails co-equal polyphony (imitative = "mush/noodling/lifeless", #0107/#0108, #0070
  WONTFIX). Periodic is the only form that houses all three stages natively, exposes the
  melody honestly (light bass), tests real phrase-direction, goes bright-major, ear-approved.
- **C4 (OP)** **Host the melody core inside the periodic model**, gated by a compile
  constant, reusing periodic's spine/grid/bass-derivation/humanisation + the existing
  `periodic_probe` harness. (Refines the earlier "new isolated model" into "new melody
  core swapped into a working form" — isolates the one variable being tuned: the melody.)
- **C5 (OP)** Stage-1 scope = a **single 8-bar binary half** (smallest auditionable unit).
- **C6 (OP)** 3/4 gesture coverage: **start simple** — proceed on the 4 curated 3/4 heads,
  accept inter-piece sameness for stage 1; expand the vocabulary later if the ear wants it.
- **C7 (OP)** Acceptance for stage 1 is **pure ear**. The #0118 gesture-stream ruler is
  `open`/research-only, untested, unwired, and **corpus-vs-corpus (cannot score a single
  piece)**; deferred to a stage-2 batch instrument behind its own Deliverable 1.

## D. Engineering discipline (Tier-1 laws)

- **D1 (OP)** Severely tighten practices. Operator's 8 proposed laws + Claude's refinements,
  ratified into `laws.md`: see [melody_checker_design](melody_checker_design.md) and the
  consolidated `docs/Tier1_Normative/laws.md`.
- **D2 (OP+PR)** SLOC law = ≤80 logical statements/module + ≤30/function (excl. blank/
  comment/docstring/import), **new modules only, no exceptions** (M008). Design-first
  (E001) = freeze interfaces/data-flow/contracts; tune generative heuristics by ear inside
  them. Tests + acceptance specced first (E003); ≥4 tests pos/neg x technical/musical (E004);
  branch + mutation coverage (E005); WCGW scaled to blast radius (E006); few big knobs (D016);
  every law has a falsifiable checker / every checker ships a rejecting fixture (E007).
- **D3 (OP)** Laws **consolidated**: merged D008<-X001..X006+L012, V001<-D009, M001<-M002..M005;
  reworded S001/L003/L002/D014/L021/L018; **deleted V002**; added A008 (functional core),
  A009 (import-direction), D016 (few big knobs), E001-E007, M008. **M006 new-files-only;
  M007 relaxed to a ~200-line soft cap.** Retired ids mapped in a Revoked appendix.
- **D4 (OP)** `validation/laws_to_modules.md` **retired** (it described the dead 2026-03
  architecture; the checker suite + laws.md are the living replacement).
- **D5 (OP)** The retroactive violation sweep is **skipped**; enforcement is **changed-files
  mode**, so existing violations clean up as files are touched. (`L022`/`BuildState` was a
  false positive — intentionally mutable for CP-SAT determinism; left untouched.)
- **D6 (OP)** Pre-commit checker suite under `workflow/tools/lawcheck/`: **cheap tier built**
  (L001/L016/L019/L022), remaining tiers designed. See [melody_checker_design](melody_checker_design.md).
- **D7 (OP)** **All new documents are prefixed `melody_`.**

## E. Git / process

- **E1** The session opened as **one body on `maurice`** (laws.md, the `melody_*` docs, the
  archived plan, the retired mapping, `lawcheck/`). The melody-core build has since been committed
  on `maurice` — stages 1-2 + the five seed-drawn knobs + the binary key shift + born-in-compass
  landed at `9c51b28` (operator-approved by ear). Close-out (when the operator says integrate):
  worktree off master -> ff master -> maurice follows, per CLAUDE.md.
- **E2** Claude does not run the test suite; flags `runtests.cmd`. Ear-gated changes are not
  merged until the operator auditions the `.mid` (rendered to `D:/Downloads`).
