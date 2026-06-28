# Phase α — capability-first register authority (ranges-first)

**Goal.** Make per-voice instrument capability an *upstream generation input* so
every note is born in range. Delete the downstream register-correction lattice.
End state: the baroque recorder consorts (duo on invention, consort on sinfonia)
compose with **zero range faults at source**; the keyboard path reduces to the
identity transform.

**Principle (operator).** Register is **one** decision, *read* by every stage —
not a chain of corrections. The prior attempt patched ranges *after* planning,
where the emit stage re-frames the octave and fights the patch. The fix is to
decide the playable set first; the planner only ever chooses within it.

This is Part A of `road3_prompt.md`. It IS finding **#0111** (the architecture +
iron rod) closing the **#0110** register-lattice diagnosis (the 9-site audit).
**#0112** (first-episode-note octave fallback) is already `implemented` — context
only. Sequence: Phase α before Phase β (`phaseb.md`); Road 2 reshapes the same
episode machinery and must build on this clean layer, not the lattice it removes.

---

## Operating rules (operator, 2026-06-27)

- **One go, no pausing.** Make musical decisions by asking Bob (`workflow/bob.md`):
  render the candidate, write Bob's perceptual assessment, decide, proceed.
- **Byte-identity guards are SKIPPED for this run** (large intentional change,
  consort output WILL change). Do **not** run or chase the `.note` / model-snapshot
  guards. The keyboard-identity invariant below is an *architecture target proven
  by construction*, not a gate you run here.
- **Correctness gates KEPT:** zero range / off-series faults on the consorts, all
  unit tests green, the checker as a backstop.
- **Operator does the final audition.** Render `.mid` to `D:/Downloads`; do not
  merge or regenerate goldens until he approves by ear (he cannot read score).

## The iron rod — D008 / D009 / D010 (no exceptions)

A half-applied rod rebuilds the lattice. Every stage obeys all three.

- **D010 — generators prevent, guards detect.** Capability bounds the choice set
  *before* selection: the solver enumerates only in-compass / in-`playable_pitches`
  candidates, so an unplayable pitch is **never produced**. The checker range fault
  (and Phase-2 `harmonic_veto`) are BACKSTOPS that must never fire on a composed
  piece. **Acceptance: with the checker disabled the output is still 100 %
  in-capability.**
- **D008 — no downstream fixes.** The correction lattice is **deleted, not
  extended**. No snap / fold / clamp fix-function ("any function that fixes things
  is illegal; fix at source"). Each decision is made once at the earliest owning
  stage; no legal choice ⇒ surface infeasibility (UNSAT), never paper over it.
- **D009 — generators use phrase_index.** Every capability-aware generator stays
  keyed on `phrase_index`: a deterministic function of `(phrase_index, capability,
  brief)`, never a piece-wide post-pass.
- **A005** — no RNG in the executor (engraving byte-reproducible for a fixed input).

---

## The single value object (the port)

`VoiceCapability` — built once, read everywhere. Does not exist yet (referenced
only in findings/docs today), so Stage 0 creates it.

```
VoiceCapability {
    compass:          (int, int)          # hard sounding range of the body
    planning_band:    (int, int)          # soft tessitura frame (octave budgeting)
    playable_pitches: frozenset[int] | None   # None ⇒ every pitch in compass
    max_leap:         int
    max_simultaneous: int
}
```

`playable_pitches = None` is the **degenerate set** = "all pitches in compass" —
every chromatic body **and the keyboard**. A range is the contiguous degenerate
case of an allowed set; a natural-brass harmonic series is the general case
(Phase 2 / `#0111`, out of scope here). **The generator interfaces are written
against "the allowed set" now**, so trumpets later are a new set-constructor, not
surgery.

Build it from the existing per-voice seams (A007 — one source of truth):
- `Scoring.voice_compass()` — `src/common/domain.py:168` (per-body hard compass).
- `Scoring.voice_planning_band()` — `src/common/domain.py:193` (per-body soft band).
- `playability.natural_harmonics(fundamental, lo, hi)` — `src/forces/playability.py:272`
  (Phase-2 source for `playable_pitches`; returns `None`-equivalent full fill for
  ranges).

Canonical home: a new `Scoring.voice_capability(v) -> VoiceCapability` method that
composes the above, threaded as the port alongside the channel the subject seam
already uses (`brief.forces → generate._compass_span_budget`, `src/subject_generator/generate.py:79`).

---

## Stages

### Stage 0 — plumbing (no consumer; byte-identical incl. consort)

1. Add `harmonics_fundamental: int | None = None` to `domain.Instrument`
   (`src/common/domain.py:81`). The data already exists in the instrument YAML +
   `ActuatorReach.harmonics`; it just cannot flow through the object the planners
   read. Defaulted field → no behaviour change (cf. the existing defaulted
   `gm_program` / `body`).
2. Add `VoiceCapability` + `Scoring.voice_capability(v)`. `playable_pitches=None`
   everywhere (ranges only). **No generator reads it yet** ⇒ output identical.

**Done-test:** keyboard + consort `.note` unchanged; no new caller.

### Stage 1 — fix the CS keyboard hardcode (cheapest real range bug)

`src/subject_generator/countersubject.py:495–502` derives the CS tessitura from
`HARPSICHORD_RH_LOW / HARPSICHORD_RH_HIGH` **unconditionally**. `#0098` re-spans
the *subject* to a recorder but leaves the *countersubject* in a 36-semitone
keyboard hand — a live range bug on every consort.

- Bind the CS tessitura to the **carrying voice's compass** via the port
  (`VoiceCapability.compass` / `Scoring.voice_compass`).
- Keyboard = harpsichord hand → the body union equals `HARPSICHORD_RH_*` → **no-op**.

**Done-test:** consort CS pitches land inside the carrying voice's compass;
keyboard CS unchanged. Ear-gate + regen consort CS goldens only.

### Stage 2 — make the compass authoritative + collapse the deciders (the crux)

Thread `VoiceCapability.compass` / `playable_pitches` into selection as a **hard
bound**, and invert "the skeleton is authoritative."

1. **Bound legal pls at enumeration** (the prevention, D010):
   - `solver_pair._voice_legal` — `src/episode/solver_pair.py:254–268`. The free-note
     branch `legal.append(list(range(lo, hi + 1)))` (`:268`) becomes
     `legal pls = { pl : base_pos + pl ∈ playable_pitches ∩ compass-band }`.
     Knot windows (`:275–`) intersect the same set.
   - `solver_path._find_path` — `src/episode/solver_path.py` (the solo / leader path;
     same intersection — see [[episode-solver-two-cost-paths]]: both paths must be
     touched or the bound is inert in one).
   - The entry / exordium octave selectors, cadence, chordal solves — same hard
     bound at selection.
2. **Clamp the knot-pl widening to the body** (stop re-admitting off-compass knots):
   - `src/episode/solver_pair.py:221–225` ("Widen pl ranges to include all knot pls
     (the skeleton is authoritative).")
   - `src/episode/solver_path.py:902–905`, `src/episode/function_realisers.py:484–487`.
   - For scored forces the body band clamps the widening; keyboard set = everything
     ⇒ widen unchanged ⇒ no-op.
3. **One register authority.** Resolve each rep's `base_pos` / `opening_octave`
   **once**, from the *drifted* line against `VoiceCapability`, anchored for
   cross-rep continuity (`#0015` / `#0023`). All downstream passes READ it; none
   re-decide. This collapses the nine deciders #0110 lists (`_compute_register`,
   `_assign_octaves`, the `opening_octave` store, `_pl_range_and_octave` re-anchor,
   the per-rep drift, `_octave_shift_if_needed`, `_uncrossed_opening_knots`, the
   emit-time `_anchor_pos_in_compass`, and the `subject_generator` clamp — the only
   one already at the right layer) toward one capability-first selector.
4. **Bound SPAN at the sequence-planning layer**, not just placement (the #0110
   half) — the direct analogue of `generate._compass_span_budget` for episode reps,
   so the line is *written* narrow enough, not folded narrow afterwards.

**The risk — front-load an adversarial design pass here.** An over-transposed
skeleton entry clamped to a tight body can go **infeasible** (CP-SAT UNSAT). Make
the skeleton transposition itself capability-aware upstream, **or** extend #0098's
re-span / seat fallback to episodes — *not* clamp-and-pray. No legal choice ⇒
surface UNSAT (D008), never paper over.

### Stage 3 — delete the dead lattice (D008)

Once the line is born in range these are dead, not merely unused — delete them and
their tests (a deleted function with live tests is doc/test drift = a defect):

- `_uncrossed_opening_knots` (`#0060`) — tests `tests/episode_renderer_test.py:427–509`,
  `tests/voice_leading_test.py:73`.
- `_octave_shift_if_needed` (the per-rep ±7).
- `_decouple_locked_knots` (`#0017`).
- the emit-time `best_octave_shift_into_compass` block-seat
  (`src/episode/episode_renderer.py:84–132`); `_anchor_pos_in_compass` collapses to
  a read — tests `tests/consort_register_floor_test.py:107–135`.
- the `#0066` "accept the crossing over an off-instrument note" surrender.
- the "skeleton is authoritative" knot-pl widening (now clamped, Stage 2.2).
- the `reg_off` threading (`#0059`).

**Sibling:** `src/entry/entry_renderer.py:251` also calls
`best_octave_shift_into_compass` (the entry path), and `entry_planner.assign_octaves`
is the #0112 sibling left untouched. Route the entry path through the same authority,
or — if exposition seats cleanly — leave it and **say so explicitly** (don't leave
the disagreement silent). Treat the `#0017` contour-lock at *extraction* (D004 —
emit an independent lower line), not by post-hoc knot re-derivation.

---

## Acceptance

- **Recorder duo (invention) + recorder consort (sinfonia): zero range faults at
  source**, across seeds, no hang. Prove with the checker *disabled* → output still
  100 % in-capability (D010).
- **Keyboard sane.** The architecture target is keyboard-identity *by construction*
  (`forces is None` ⇒ every register pass a no-op). Road3 does not run the
  byte-identity guard, so prove it the relaxed way: a targeted **octave-equality
  unit test** on a keyboard invention/sinfonia + a **spot-audition** of one keyboard
  invention (the port did not break the common case).
- **Trumpet-ready (seam only).** Swapping `playable_pitches` to a harmonic set must
  flow the same path with no generator-interface change (don't build it; prove the
  seam admits it).
- **Falsifiable tests (validators must reject):** a fixture recorder voice whose
  natural line would breach compass ⇒ assert **zero** out-of-compass pls emitted
  (the prevention, not the detection). A validator that has never failed proves
  nothing.

## Incremental sequence (report range-fault counts at each step)

- **α.0** Stage 0 plumbing → confirm no caller, output unchanged.
- **α.1** Stage 1 CS hardcode + Stage 2 solver-within-capability on the **recorder
  duo** (invention, seed 42) → fault count (today: `pitch 50/52/77 outside [53,76]`).
- **α.2** extend to the **consort** (sinfonia: middle voice + free tail) → counts.
- **α.3** Stage 3 delete the dead lattice; keyboard octave-equality test + spot-audition;
  full suite green.
- **α.4** Bob's written assessment, then render `.mid` to `D:/Downloads` for the
  operator's audition.

## Ground-truth repro

```
python tools/compose_cli.py briefs/sinfonia_probe.yaml --out <scratch> --mechanical
```
sinfonia C, seed 42. `.note` is CSV `offset,midi,duration,track,bar,beat,pitch`
(track = voice). Watch faults TODAY with
`--ensemble baroque_recorder_consort` / `baroque_recorder_duo`. The default
`bfo_wind_trio` never breaches range, so Part A does not by itself make the
sinfonia nicer — that is Phase β.

## Process / git

- Fresh **external** worktree: `wt.cmd <topic>` (branch `s/<topic>` off `master`
  @ `cd82576`), at `serenda-wt\<topic>`.
- Front-load the adversarial design pass on the Stage 2 contract change before coding.
- `#0111` already covers this — flip its `disposition` to `implemented` + append
  `## Resolution` in the fix commit; `#0110` likewise (it is the symptom this closes).
- `log.cmd` on the branch before integrating.
- Ear-gate: render before/after `.mid` to `D:/Downloads`; await the operator's final
  audition before the atomic ff to `master` + the `maurice` ff + worktree prune
  (CLAUDE.md GIT close-out). Do **not** merge or regenerate sinfonia goldens first.

## Do NOT touch

- The `forces is None` early-return no-op discipline (`generate.py:94–95`;
  `voice_compass` / `voice_planning_band` body-union, `domain.py:184/203`).
- The `#0098` natural-first-then-re-span ordering (prevents the seed-42 parallels
  regression).
- The humanisation RNG boundary (past engraving — the one sanctioned RNG).
- The episode *transposition* itself: it is sound (the defining Baroque sequence
  gesture, the identical formula drives the harmonic grid). The **register-correction
  lattice** is the smell, not the transposition.

## Key files

`src/common/domain.py`, `src/forces/playability.py`,
`src/subject_generator/{generate.py,countersubject.py,harmony.py}`,
`src/episode/{render_grids.py,render_repetition.py,render_knots.py,solver_pair.py,
solver_path.py,function_realisers.py,episode_renderer.py,episode_planner.py}`,
`src/entry/entry_renderer.py`, `src/planner/entry_planner.py`, `src/exordium/`,
`src/cadence*/`, `src/chordal/`, `src/checker/`.
