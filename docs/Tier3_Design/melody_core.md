# Melody Core — back-to-basics, periodic-hosted (DRAFT spec, pending operator approval)

**Status:** this is the **INTENT** tier. No code until the operator signs off.
**Author intent (operator, 2026-06-29):** "go back to basics." Build a new,
simpler melody generator and tune it by ear until it is *nice*. Walk before run.

**The `melody_*` document set** (all new docs are prefixed `melody_`):
- [melody_core](melody_core.md) — intent + the staged walk (this doc).
- [melody_decisions](melody_decisions.md) — the full decision ledger of the session.
- [melody_design](melody_design.md) — complete design + frozen interfaces.
- [melody_implementation_plan](melody_implementation_plan.md) — gated build, stage by stage.
- [melody_checker_design](melody_checker_design.md) — pre-commit law enforcement.
- [melody_debugging](melody_debugging.md) — the single-instrumented-run debugging method.

## 0. One-paragraph summary

A new **melody core** — a goal-directed monophonic line generator seeded by the
curated Bach head-gesture vocabulary — is hosted **inside the existing `periodic`
(minuet/dance) model**, gated by a compile-time constant. When the constant is
OFF (the default), `periodic` runs the current `render_gait` path unchanged and the
byte-identity guard passes. When ON, the melody core replaces the soprano-melody
stage of `render_gait`; the existing **harmonic spine, phrase plan, bass derivation,
and humanisation are reused untouched**. The fugue is not abandoned — it is the
"run", reachable later by feeding the same voice-agnostic core a subject-length
budget plus the existing real/tonal answer and (decoupled) entry scheduling.

## 1. Why periodic (not imitative)

The form comparison + ear record are decisive: serenda **succeeds at melody-led
homophony** (periodic, figuration, variation all ear-approved) and **fails at
co-equal polyphony** (imitative — operator's own "mush / noodling / lifeless /
all chattering", #0107/#0108; #0070 WONTFIX). Imitative is the run *and* the swamp.

Periodic is chosen over the other homophonic forms because it is the **only form
that houses all three walk-stages natively**, it **exposes the melody honestly**
(light bass, no hypnotic ground to flatter a weak tune), tests **real phrase
direction** (arch + medial cadence + return), goes **bright major**, and is
**ear-approved** with an **existing staged probe harness**.

## 2. The walk, mapped onto the periodic host

| Stage | Goal | In the periodic host |
|---|---|---|
| 1 | a nice short melodic idea | melody core on a **single 8-bar binary half** (operator ruling 2026-06-29); tune by ear until one phrase sings |
| 2 | ~25 bars of nice melody with direction | scale `total_bars` to a full minuet; the binary spine gives large-scale direction (medial PAC + return), the core must give **phrase-level** direction |
| 3 | a bass that adapts to the soprano | **already inherited** — `_gait_bass_pos` derives a consonant, parallel-clean bass below each melody note. Stage 3 work = *validate/tune* that bass against the new melodies, not build a new one |

Consequence: in this host the walk's effort concentrates on **stages 1–2 (the
melody)** — exactly the variable we want to isolate.

## 3. Architecture — the exact seam

Planning and surrounding stages are **reused unchanged**:

- `PeriodicModel.plan_spine(...)` — binary `I → V ‖ V → I`, medial PAC in the
  dominant at the midpoint, final PAC in tonic. *(periodic.py:108–132)*
- `plan_figuration_progression(span_bars, cycle)` → per-span root-degree
  progression. *(progression_planner.py:26)*
- `plan_harmonic_grid(...)` → the authoritative per-bar functional grid.
  *(harmonic_planner.py:822)*
- `GaitVariant` draw (`peak_fraction`, `peak_steps`, motif/rhythm/cadence ranks).
  *(periodic.py:188–195; domain.py:419–424)*

**The single swap point** is the soprano-melody generation inside the per-span
render call. `PeriodicModel.render_body` (periodic.py:228–250) loops:

```python
for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
    gait_notes = render_gait(
        spec=fg, scoring=scoring, bar_length=bar_length,
        metre=brief.metre, harmonic_grid=plan.harmonic_grid,
    )
```

becomes:

```python
for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
    if PERIODIC_USE_MELODY_CORE:
        from figuration.melody_core import render_melody_core   # lazy import (byte-identity when OFF)
        gait_notes = render_melody_core(
            spec=fg, scoring=scoring, bar_length=bar_length,
            metre=brief.metre, harmonic_grid=plan.harmonic_grid,
        )
    else:
        gait_notes = render_gait(
            spec=fg, scoring=scoring, bar_length=bar_length,
            metre=brief.metre, harmonic_grid=plan.harmonic_grid,
        )
```

`render_melody_core` has the **same signature and return type** as `render_gait`
(`-> list[Note]`), so everything downstream is unchanged.

**Replaced** (the soprano stage of `render_gait`): `_phrase_rhythm`,
`_arch_offset`, `_nearest_chord_tone`, `_walk_melody_pitches`.
**Kept verbatim** (so the new melodies inherit them): the bass derivation
`_gait_bass_pos` *(gait_renderer.py:303–313, used 511–538)* and `spell_and_emit`
*(gait_renderer.py:554)*. The new core emits the same raw melody structure the bass
stage already consumes.

## 4. The melody-core algorithm (the heart)

Goal-directed construction over the harmonic grid — **not** a legal random walk
(that is what the pre-mortem flagged would noodle). Two decoupled planes (the
operator's validated gesture method): a **tonal-direction** plane and a **rhythm**
plane.

Per span `fg`, given the grid slice, bar range, metre (3/4), `GaitVariant`, ranges:

1. **Head.** Draw a curated head gesture from `gesture_seeds(brief, total_dur,
   length_bars, bl, rng)` (filtered to 3/4). Its signed `intervals` + `durations`
   become the phrase's **primary motif** (replacing the `motif_rank` cell). This is
   the characterful Bach DNA at the opening.
2. **Tonal-plane goal skeleton — computed from budget (D005).** Place the
   structural goal pitches the line must reach: the **phrase peak** (position from
   `peak_fraction`, height from `peak_steps` — `_arch_offset`'s role, kept), the
   **cadential goal** (the degree at the span's cadence bar, from the grid), and one
   or two **interior turning points**. Goals are *derived* from span length + grid,
   never read from a table.
3. **Rhythm plane — computed from budget.** Per-bar rhythm from the bar budget +
   the head's rhythmic character (`_phrase_rhythm`'s role). Decoupled from the tonal
   plane.
4. **Idiom fill.** Connect successive goal pitches with stepwise / head-idiom
   motion, chord tones on strong beats (`_nearest_chord_tone` / `_walk_melody_pitches`
   roles), within a singable span. Enforce **asymmetry** (D006).
5. **Emit** melody notes → existing `_gait_bass_pos` (stage 3) → `spell_and_emit`.

Note: because `plan_harmonic_grid` fixes the harmony **up front**, the melody is
composed *to a guaranteed-coherent spine*. This **sidesteps the "harmony-blind
monophony meanders" trap entirely** — there is no harmony-blindness. (See §8 for
the honest cost of this.)

## 5. The compile constant

```python
# common/constants.py, beside SEED_FORM_VARIES_* (line ~143)
# Melody-core gate: when True the periodic model uses the new goal-directed
# melody core; when False (default) it uses the legacy gait_renderer, keeping
# every existing genre byte-identical. Flip to True to audition in the lab.
PERIODIC_USE_MELODY_CORE: bool = False
```

- **Default False** → byte-identity preserved. The existing guard input
  `minuet_C_42` already pins the periodic OFF-path, so no guard change is needed to
  protect it.
- **Lazy import** of `figuration.melody_core` *inside* the `if` branch → zero
  module-level side effects when OFF (no cache warmed, no YAML read).
- Any RNG the core draws uses the already-threaded `content_rng` with a **new
  reserved salt** (mirroring `SEED_FORM_TIER2_SALT = 307`); sorted iteration over
  gestures, one draw per degree-of-freedom (A005).
- This is **not** a default-model flip — `periodic` is still selected by
  `composition_model: periodic` in genre YAML. So the B2 corpus-churn risk does not
  arise here; the constant only changes *how periodic renders its melody*.

## 6. Falsifiable validator + fixtures (CLAUDE.md mandate)

A validator that has never failed proves nothing. `melody_core_test.py` ships, each
check with a fixture it **rejects** (mirroring `tests/periodic_test.py` and
`tests/gait_test.py`):

- **strong-beat chord tones** — reject a melody that attacks a non-chord-tone on a
  strong beat.
- **phrase arch** — reject a flat line whose peak is not near `peak_fraction`.
- **cadential landing** — reject a phrase whose cadence bar misses the grid's
  cadential degree.
- **asymmetry (D006)** — reject a palindromic / exact-shifted-repeat line.
- **determinism (A005)** — same brief+seed ⇒ identical `(onset, pitch, duration,
  voice)` (mirror `check_minuet_gait_is_deterministic`).
- **fault-clean** — rendered minuet has no `severity == "error"` faults (mirror
  `check_minuet_gait_renders_fault_clean`).
- **byte-identity OFF** — with the constant False, `minuet_C_42` stays byte-identical
  (existing guard). A separate ON-golden is added once the core is ear-accepted.

## 7. Determinism & laws checklist

- **A005** seeded `content_rng` + reserved salt; sorted gesture iteration; one draw
  per DOF; deterministic engraving.
- **D005** goal skeleton + rhythm computed from the bar budget; **no variant tables**.
- **D006** asymmetry asserted.
- **Empty gesture pool throws** (fallback is a sin): after `gesture_seeds(...)`,
  `assert seeds, "<metre>/<affect>: curated 3/4 pool exhausted — brief bug, not a
  fallback"`. Never silently fall through to enumeration.
- **YAML hostile**: reuse `load_head_gestures`' assert-every-field discipline; no
  try/catch; asserts not `raise`.
- **A007 DRY**: reuse `plan_spine` / `plan_harmonic_grid` / `plan_figuration_progression`
  / `_gait_bass_pos` / `spell_and_emit` / `gesture_seeds`; build no parallel utilities.

## 8. Fugue-reachability guardrail

The melody core is **voice-agnostic (D011)**: its contract is "a melodic line over a
harmonic grid, reaching a goal skeleton, opened by a head." The *role* (minuet
soprano now; fugue subject later) is just a different **budget + grid + cadence
goal**, not a baked-in branch. Therefore:

- Build the core so the head/goal/fill steps take the grid + budget as inputs and do
  **not** assume "minuet."
- **Deferred, not deleted:** `answer_generator` (real/tonal) and imitative entry
  scheduling stay available for the fugue rung. Do **not** wire them now.
- **Caution — leave doors open, don't build corridors:** no entry/imitation/answer
  machinery during this walk. The only debt owed to the future fugue is the
  voice-agnostic core signature.

## 9. Evaluation loop

`compose(brief_dict={"genre": "minuet", "home_key": ..., "seed": ...},
humanise_profile="harpsichord/baroque")` → `.note` (mechanical, byte-checked) +
`.mid` (reprises expanded for the binary halves). Audition the `.mid` (operator ear
only; render HQ via the lab shadow runner to `D:/Downloads` as needed). The
`periodic_probe` staged method is the template: iterate the melody on a fixed
form/surface, ear-gate, don't merge until the operator auditions.

## 10. What this does NOT address (honest gaps)

1. **No automated "nice" oracle — and no single-piece ruler either.** Stages 1–2 are
   gated on the operator's ear. The #0118 gesture-verb discriminator is `open`,
   validated as a *method* only: research-only code (`gestures/research/validate_method2.py`,
   Deliverable 1 to promote it = undone), no pytest fixtures, not wired into any
   pipeline. Crucially it is **corpus-vs-corpus** (needs ~30+ pieces/composer for
   centroids) — it **cannot score a single piece**. The only single-piece tool
   (`tools/bach_ruler.py`) is **order-blind** (marginal interval/pitch/duration
   histograms), so it would pass a directionless line with Bach-like statistics — the
   opposite of what we need. So: **pure ear for stage 1**; the ruler is a **stage-2
   batch instrument** (serenda-corpus vs Bach), gated behind its own Deliverable 1
   (promote to a tool + wire the 3 falsification fixtures as pytest). The bottleneck
   for stage 1 is audition bandwidth, not code.
2. **3/4 gesture coverage is thin: only 4 of 23 curated gestures pass the 3/4
   filter** (`scalar_run_3_34`, `triadic_leap_fill`, `chromatic_lamento_4`,
   `dance_minuet_step`). Every minuet would open from one of four heads → inter-piece
   sameness risk ("surface variety is not real variety"). Mitigation: mine more 3/4
   Bach heads before stage 2, or accept the limitation for stage 1 and flag it.
3. **The inherited bass was tuned to the old gait melodies.** New gesture-driven
   melodies (wider leaps, different contours) may stress `_gait_bass_pos`; stage 3
   may need bass-derivation *tuning*, even though no new bass engine is built.
4. **Harmony leads, melody follows (a deviation from the cello-suite ideal).**
   `plan_harmonic_grid` fixes harmony first; the melody is composed *to* it. This
   removes the meander risk but means the line does not *imply* its own harmony — if a
   great tune wants a chord the grid didn't pick, it can't have it. Acceptable for
   the walk (de-risks); revisit if the ear finds the melody harmonically straitjacketed.
5. **Periodic grammar won't transfer to the fugue** — only the melody *core* does.
   The fugue needs its own decoupled entry/answer assembly later (§8).

## 11. Operator decisions (2026-06-29)

- **Stage-1 scope**: RESOLVED → a **single 8-bar binary half**. The smallest
  auditionable unit; the medial-cadence/return structure of the full binary is
  deferred to stage 2.
- **3/4 coverage**: RESOLVED → **start simple**. Proceed on the 4 curated 3/4 heads
  and accept inter-piece sameness for stage 1; expand the 3/4 vocabulary later
  (before/at stage 2) if the ear wants more opening variety.
- **Ruler triage (#0118)**: RESOLVED → **pure ear for stage 1**. The #0118 ruler is
  `open`/research-only, untested (no pytest), unwired, and **corpus-vs-corpus, not a
  single-piece scorer** (the one single-piece tool, `bach_ruler.py`, is order-blind).
  Deferred to a **stage-2 batch instrument** behind its own Deliverable 1 (promote
  `validate_method2.py` to a tool + wire the 3 falsification fixtures as pytest).
