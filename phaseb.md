# Phase β — direction + conversation (Road 2)

**Precondition.** Phase α (`phasea.md`) has landed: the register layer is
capability-authoritative and the correction lattice is deleted. Road 2 reshapes the
**same** episode machinery, so it must build on that clean layer — never on the
lattice α removed. **Sequence α before β** (operator directive).

**Goal.** The 3-voice sinfonia development reads as **conversation with direction**
— not three simultaneous noodlers. Target span: the **Am development, bars 14–18**
(dense: v0/v1/v2 ≈ 6–9 attacks/bar; e.g. bar 14 = 8/9/5, bar 17 = 6/9/9, bar 18 =
7/9/8).

This is Part B of `road3_prompt.md`. File a **new finding (#0113)** for the model
(next free id; scope `src/episode` + `src/planner`).

---

## Diagnosis — noodling is a DIRECTION problem, not a note-count one

Thinning gives *"sparser noodling,"* not music. **`#0107` (gate-figuration-by-
function) was built and ear-REJECTED** — "still far too dense, mushy, noodling."
The mush is **two thematic voices both figuring 16ths at once**; thinning the
*foundation* bass does nothing. So density-reduction is the wrong axis, and
gating-by-function *alone* is insufficient — that path is closed (`#0107` wontfix).

The fix is to give the development somewhere to go and someone to lead.

## The three requirements (the model to build)

1. **Phrase goals.** Figuration climbs / falls toward a target (registral apex,
   cadential arrival) so a line *goes somewhere*.
2. **Motivic shape.** Figures relate to the subject head / a developing motif, not
   generic 16th-fill (the distinctive-head-inaudible problem, cf. `#0070`).
3. **Lead handed between voices.** One voice carries a clear gesture while the
   others *genuinely recede* (real figure / ground), handing off **by phrase**. At
   most **one figuring voice at a time** (maybe two in explicit dialogue). This is
   the lever #0107 missed: the lead must be *exclusive per phrase*, not merely
   function-weighted.

Interesting > academic; correctness still required (pick the livelier of the
correct options).

## AUDIT existing machinery BEFORE building new (chaz's rule; A007 / L017)

Much of "direction" may already exist, latent and unwired. Read these before
authoring anything new (see [[search-existing-before-writing]]):

- **Tension curves** — `src/planner/arc_planner.py`.
- **Function schedule + preference DP** — `src/planner/function_preferences.py`,
  `src/planner/function_schedule.py`, `data/texture/function_preferences.yaml`,
  `data/texture/functions.yaml`.
- **Phrase goals / contour apex** — `_compute_contour_targets` (already consumed in
  `src/episode/solver_pair.py:227–234`).
- **Lead handoff** — the `LeadSchedule` (v1.7 Phase 4: `round_robin` default /
  `woven` opt-in).
- **Figure-mining / figurenlehre pipeline** — see
  [[figure-mining-machinery-inventory]] (the extraction pipeline already exists;
  only cross-composer distinctiveness ranking is missing).

## Where the density lives (the levers)

- Each voice's **figured grid** comes from a rhythm transform:
  `apply_transform` (`src/episode/rhythm_transform.py:292`) +
  `_follower_rep_grid` (`src/episode/render_grids.py:216`), driven by
  `spec.transform_schedule[r]` / `follower_transform_schedule[r]`
  (built in `src/episode/section_builder.py:56`, applied in
  `src/episode/render_repetition.py:169–172`).
- **Figure targets** — `render_knots._figure_targets`
  (`src/episode/render_knots.py:531`), chosen **independent of contrapuntal
  function** today (the gap).
- The **joint solve** `solver_pair.solve_episode_joint` fills pitches.
- **Foundation voices** route through `src/episode/function_realisers.py`.

## The model (proposed)

Bind density, motivic content, and lead to a **per-phrase** plan keyed on
`phrase_index` (D009):

1. **Exclusive lead per phrase.** Extend / drive the `LeadSchedule` so exactly one
   voice figures per phrase (two only in explicit dialogue); the figured-grid
   density of a non-lead voice drops to a sustained / sparse foundation. Unlike
   `#0107`, this gates on *who leads*, not on function weight — the two-thematic-
   voices mush cannot recur because only one thematic voice figures at a time.
2. **Phrase goal.** Bind the figure target / contour apex to a per-phrase registral
   or cadential goal — extend `_compute_contour_targets` (and `_figure_targets`) to
   take a phrase goal as a deterministic function of `phrase_index` (D009).
3. **Motivic shape.** Derive the lead's figure from the **subject head** via the
   figure-mining pipeline rather than generic 16th-fill, so the development is
   *about* the subject (cf. `#0070`).

Every new generator stays keyed on `phrase_index` and pure (A005 / D009). No
downstream fix (D008): decide density / lead / goal at the planning stage that owns
it, never repair the texture after the solve.

## Then revive #0108 (coupled, render-only)

Once the texture reads right, revive **`#0108`** (OPEN): the mix foreground tracks
the busiest / active voice in episodic spans. **Render-only — engraving stays
byte-identical**, so it lands normally (no ear-gate on the notes, only the mix).

## Acceptance

- The **Am development (bars 14–18)** reads as conversation with direction — not
  three simultaneous noodlers.
- **Bob's written assessment first** (perceptual only), then the **operator's
  audition** (`.mid` to `D:/Downloads`; `.mid` is enough). Do **not** merge or
  regenerate the sinfonia goldens until the operator approves by ear.
- Correctness gates kept (Phase α's iron rod still applies): zero range faults,
  full suite green, checker as backstop.

## Ground-truth repro

```
python tools/compose_cli.py briefs/sinfonia_probe.yaml --out <scratch> --mechanical
```
sinfonia C, seed 42. `.note` CSV = `offset,midi,duration,track,bar,beat,pitch`
(track = voice). `.trace` reports per-section per-voice note counts + figure
selections ("Phase F") — read it to measure density and lead before/after.

## Process / git

- Same branch / worktree as Phase α, or a fresh `wt.cmd <topic>` off the α tip.
- Front-load an adversarial design pass on the direction model (the LeadSchedule
  contract + phrase-goal binding) before coding.
- File **`#0113`** (`road2-development-direction-conversation`, scope
  `src/episode` + `src/planner`). `#0107` stays `wontfix`; link it and `#0108`.
- `log.cmd` on the branch before integrating.
- Ear-gate every consort-changing step (Bob "same or better"); await the operator's
  final audition before the atomic ff to `master` + the `maurice` ff + worktree
  prune.

## Key files

`src/episode/{render_repetition.py,render_middle.py,function_realisers.py,
solver_pair.py,figure_select.py,render_knots.py,render_grids.py,rhythm_transform.py,
section_builder.py}`,
`src/planner/{function_preferences.py,function_schedule.py,arc_planner.py}`,
`data/texture/{function_preferences.yaml,functions.yaml}`.
