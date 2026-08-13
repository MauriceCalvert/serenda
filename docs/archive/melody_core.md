> **ARCHIVED 2026-08-13** — Design for the melody-core code (built, gated OFF, never enabled). The code is the source of truth; this is historical intent. Kept for history; not current direction.

# Melody Core — back-to-basics, periodic-hosted

**Status:** stages 0–2 are **BUILT** (committed 9c51b28), gated OFF by default
(`PERIODIC_USE_MELODY_CORE`); the OFF corpus is byte-identical. The sections below
that still read in the intent voice are kept; where the build diverged from the
original sketch this doc cites the landed code symbol.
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
| 3 | a bass that adapts to the soprano | the core derives its own consonant bass (`melody_core.melody_bass.derive_bass`), following the bass twin of the global contour (`variant.bass_targets`) in its planning band. Stage 3 work = *validate/tune* that bass against the new melodies |

Consequence: in this host the walk's effort concentrates on **stages 1–2 (the
melody)** — exactly the variable we want to isolate.

## 3. Architecture — the exact seam

Planning and surrounding stages are **reused unchanged**, with one gated spine
override:

- `PeriodicModel.plan_spine(...)` — binary `I → V ‖ V → I`. **The key journey is
  now gated on the constant** *(periodic.py:113–180)*: the OFF (legacy) path keeps
  the 3-waypoint journey where the dominant region is the 2-bar medial cadence
  alone (a weak modulation); the ON path lays a 4-waypoint journey that **holds the
  dominant into the second half** so the development half genuinely opens and sits
  in V before returning to tonic ahead of the final PAC. See §3.1.
- `plan_figuration_progression(span_bars, cycle)` → per-span root-degree
  progression. *(progression_planner.py:26)*
- `plan_harmonic_grid(...)` → the authoritative per-bar functional grid.
  *(harmonic_planner.py:822)*
- `GaitVariant` draw (`peak_fraction`, `peak_steps`, motif/rhythm/cadence ranks).
  *(periodic.py:188–195; domain.py:419–424)*

**The single swap point** is the soprano-melody generation inside the per-span
render call. `PeriodicModel.render_body` (periodic.py:310–342) loops:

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
        from figuration.melody_core.melody_core import render_melody_core   # lazy import (byte-identity when OFF)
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

### 3.1 The binary key shift (ON path)

A piece must have an audible **key shift** (operator 2026-06-30). On the ON path
`plan_spine` *(periodic.py:139–153)* gives the core the full `I → V ‖ V → I`
motion: a 4-waypoint key journey `[(1, home), (midpoint−1, dom), (midpoint+1, dom),
(return_bar, home)]` that **holds the dominant into the development half** — the
second half opens in V, sounds the dominant's leading tone through its middle, and
returns to the tonic at `return_bar = midpoint + 1 + (total_bars − midpoint) // 2`,
ahead of the final cadence. So the second half is *genuinely in V*, not a tonic
repeat of the first.

The OFF (legacy gait) path keeps the original 3-waypoint journey `[(1, home),
(midpoint−1, dom), (midpoint+1, home)]`, where the dominant is tonicised only across
the 2-bar medial cadence. Both branches feed `plan_harmonic_grid`, so the grid (and
therefore each bar's local key in `MelodyFrame`) follows whichever journey is
active. The override is fully gated, so the OFF corpus is byte-identical.

**Replaced** (the soprano stage of `render_gait`): the per-bar arch-as-deviation.
`_arch_offset` (the old per-bar deviation added to a reset base) is **not** carried
into the core — its job is now the planner's whole-piece register trajectory
(`plan_register_trajectory` → `variant.register_targets`; §4 step 2). `_arch_offset`
still lives in `gait_renderer.py:216` for the **OFF** gait path (and in
`ground_renderer.py`); the core simply does not use it.
**Reused unchanged by the core** (A007): `_phrase_rhythm`
*(gait_renderer.py, via `melody_rhythm.rhythm_plane`)*, `_nearest_chord_tone` and
`_walk_melody_pitches` *(via `melody_fill`)*, the bass derivation, and
`spell_and_emit`. The core derives its own consonant bass with
`melody_core.melody_bass.derive_bass` (it follows the bass twin of the global
contour, `variant.bass_targets`) and emits through the shared `spell_and_emit`
tail. The core emits the same raw melody structure the spell-and-emit stage
already consumes.

## 4. The melody-core algorithm (the heart)

Goal-directed construction over the harmonic grid — **not** a legal random walk
(that is what the pre-mortem flagged would noodle). Two decoupled planes (the
operator's validated gesture method): a **tonal-direction** plane and a **rhythm**
plane.

Per span `fg`, given the grid slice, bar range, metre (3/4), `GaitVariant`, ranges:

1. **Head.** `choose_head(brief, span_bars, bl, rng)` *(melody_head.py)* draws the
   opening motif from the **mined per-composer head vocabulary**
   (`src/corpus/vocab/<composer>_gestures.yaml`, unioned across
   `MELODY_HEAD_COMPOSERS`), preferring a head whose mined habitat matches the
   piece mode. This **replaces the retired hand-authored `gesture_seeds` /
   `head_gestures.yaml`**. Two filters keep the head **born-in-compass by gesture
   selection**: chromatic heads are skipped (the core walks diatonic positions),
   and `_HEAD_REACH_CAP = 5` excludes octave-lurch heads whose reach cannot share
   the register with the contour + key shift without overflowing the compass. The
   head's signed `intervals` + `durations` are carried on the `GaitVariant` and
   become the phrase's primary motif. **The head pervades every bar** (see step 4),
   not just bar 0.
2. **Register frame — the planner's GLOBAL contour, laid up front (D005, A005).**
   The phrase shape is **no longer a per-bar deviation snapped back to a fixed
   centre.** In the planner, `plan_register_trajectory(contour, register_offset, n,
   lo, hi)` *(melody_skeleton.py:56)* lays one register target per bar of the WHOLE
   piece, tracing the piece's overall contour; the melody targets ride on
   `variant.register_targets` and a bass twin on `variant.bass_targets`. In the
   executor, `build_frame` *(melody_skeleton.py:141)* seats each bar's chord root at
   the **octave nearest that bar's planned target**, reserving the head's reach so
   the realised line is born in compass. `goal_skeleton` *(melody_skeleton.py:199)*
   then makes **each bar's anchor IS its planned register base** — the contour is
   carried in the base itself, so a rising/falling piece net-displaces. (The
   former per-bar argmin to the fixed `GAIT_MELODY_TARGET_MIDI` ~G4 — the "return to
   the norm" that capped the knobs — is removed.)
3. **Rhythm plane — computed from budget.** `rhythm_plane` *(melody_rhythm.py)*
   reuses the gait `_phrase_rhythm` cell machinery (A007) but over the **wider**
   `GAIT_MELODY_CORE_COUNT_RANGE = (2, 6)` and honouring the variant's seed-drawn
   `density` (see §4.1), so two seeds differ sparse-vs-busy. Decoupled from the
   tonal plane. Every cell still attacks every strong beat, so the bass consonance
   guarantee holds.
4. **Idiom fill — the head sequenced across the arch.** `fill_line`
   *(melody_fill.py:91)* restates the head's interval shape from **every bar's arch
   anchor** (`_head_positions`): the characterful idiom is sequenced up and down the
   global contour and *generates* the line — it is not a one-bar ornament the rest
   of the phrase ignores. Strong beats, and any note reached or left by a skip, snap
   to the nearest chord tone (`_nearest_chord_tone`); a true passing tone (step-in,
   step-out) is kept literal. The **final** bar settles to its cadential goal with
   the gait walk (`_walk_melody_pitches`). The constructed line is asserted
   **asymmetric** (D006, `assert_asymmetric`).
5. **Emit & guard.** Melody + the core's own consonant bass (`derive_bass`) →
   `spell_and_emit` → the **single-exit born-in-compass assert** (§4.2). No octave
   fold; the line is seated in register at source.

Note: because `plan_harmonic_grid` fixes the harmony **up front**, the melody is
composed *to a guaranteed-coherent spine*. This **sidesteps the "harmony-blind
monophony meanders" trap entirely** — there is no harmony-blindness. (See §8 for
the honest cost of this.)

### 4.1 The five seed-drawn knobs

Drawn once per piece in the planner (`build_spans`, ON path only) and replayed
deterministically (A005). Each has a falsifiable test in
`tests/melody_core_test.py`:

| Knob | Source | What varies | Test |
|---|---|---|---|
| **contour** | `GAIT_CONTOURS` = arch/rising/falling/valley | the whole-piece trajectory shape; `plan_register_trajectory` net-displaces a rising/falling piece | `check_contour_varies` |
| **register** | `GAIT_REGISTER_OFFSETS` = (−8,−4,0,4,8) | shifts the trajectory **centre**; the contour swing is bounded to `_CONTOUR_AMPLITUDE_FRAC = 1/3` of the realizable band so register has room | `check_register_varies` |
| **harmony** | `GAIT_PROGRESSION_CYCLES` (5 cycles) | the per-span root-degree progression | `check_harmony_varies` |
| **density** | `GaitVariant.density` from `GAIT_DENSITY_CHOICES` = (2,3,4,6); the rhythm plane uses the wider `GAIT_MELODY_CORE_COUNT_RANGE` = (2,6) and `_phrase_rhythm` filters cells to that note count | sparse ↔ busy. (OFF gait keeps `GAIT_MOTIF_COUNT_RANGE` = (3,4) via the default `count_range`.) | `check_density_varies` |
| **cadence** | the seeded medial cadence type / suspension / tells per slot (#0071) | the medial cadence colour | `check_cadence_varies` |

The **contour** and **register** knobs are deliberately independent:
`plan_register_trajectory` swings the contour by `±amp` (amp = `1/3` of the band)
about a centre, and `register_offset` shifts the centre (clamped so the swing still
fits the band) — so one knob does not eat the whole band.

### 4.2 The fold is gone — single-exit born-in-compass assert

The line is seated in register **by construction** (step 2: each bar's base is
seated at the octave nearest its planned target, with the head's reach reserved).
The illegal octave-FOLD `_into_compass` is **removed**. In its place,
`render_melody_core` returns through a **single exit** that calls
`common.range_guard.assert_in_range` *(melody_core.py:105)*: every emitted note
must sound within its voice instrument's range (`Instrument.in_range`; voice ==
instrument). An out-of-range note is a register **bug** to fix at source — never
folded, clamped, or nearest-snapped after the fact (operator law 2026-06-29;
L003 / L025 / D008). The guard is falsifiable: `check_range_assert_rejects_out_of_compass`
feeds it an out-of-range note and proves it fires, and
`check_melody_core_is_born_in_compass` proves real renders pass it across seeds and
both composers.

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
- Every seeded choice is drawn in the **planner** (`build_spans`) off the
  already-threaded `content_rng`, **after** every legacy variant draw — so the OFF
  stream is untouched and the executor (`render_melody_core`) draws no RNG (A005).
  One draw per degree-of-freedom; the empty head pool throws (no fallback).
- This is **not** a default-model flip — `periodic` is still selected by
  `composition_model: periodic` in genre YAML. So the B2 corpus-churn risk does not
  arise here; the constant only changes *how periodic renders its melody*.

## 6. Falsifiable validator + fixtures (CLAUDE.md mandate)

A validator that has never failed proves nothing. `tests/melody_core_test.py` ships
the E004 four-test matrix plus the per-knob and born-in-compass checks, each with a
fixture it **rejects**:

- **byte-identity OFF** — with the constant False, `minuet_C_42` re-renders
  byte-for-byte to the committed golden (`check_off_path_is_byte_identical_to_golden`);
  the OFF path draws no head (`check_off_path_draws_no_head`); flipping the constant
  flips the path (`check_constant_flips_the_render_path`).
- **positive technical** — degrees in 1..7, a chord tone on every strong beat, every
  note in compass, deterministic per seed (`check_positive_technical`).
- **negative technical** — an exhausted head pool is REJECTED at source, never
  silently filled (`check_negative_technical_empty_pool_is_rejected`, L021).
- **positive / negative musical** — the arch contour peaks in the interior and lands
  on a cadential chord tone (`check_positive_musical`); a flat skeleton and a
  palindrome are rejected by the arch and D006 checks
  (`check_negative_musical_flat_and_palindrome_are_rejected`).
- **born-in-compass** — `assert_in_range` rejects an out-of-range note
  (`check_range_assert_rejects_out_of_compass`) and real renders pass it across
  seeds/composers (`check_melody_core_is_born_in_compass`).
- **head pervades the inner bars** — two contrasting heads change inner-bar notes,
  not just bar 0 (`check_head_pervades_inner_bars`, the rejecting fixture for the
  bar-0-only fill).
- **the five knobs vary** — `check_contour_varies`, `check_register_varies`,
  `check_harmony_varies`, `check_density_varies`, `check_cadence_varies` (§4.1);
  plus `check_melody_varies_by_seed`.
- **key shift / development** — the development half differs from the opening half
  (`check_development_half_differs_from_opening`).
- **fault-clean** — the ON-path audition piece has no `severity == "error"` faults
  (`check_on_path_audition_piece_is_fault_clean`).

## 7. Determinism & laws checklist

- **A005** seeded `content_rng` + reserved salt; sorted gesture iteration; one draw
  per DOF; deterministic engraving.
- **D005** the per-bar anchors and rhythm are computed from the bar budget + grid
  (no per-bar deviation table). The five knobs (§4.1) are A005 **seeded draws** from
  fixed repertoires (`GAIT_CONTOURS`, `GAIT_REGISTER_OFFSETS`, `GAIT_DENSITY_CHOICES`,
  `GAIT_PROGRESSION_CYCLES`, cadence tells) — one draw per degree-of-freedom in the
  planner, replayed deterministically — mirroring the legacy `GaitVariant` draws.
- **D006** asymmetry asserted.
- **Empty head pool throws** (fallback is a sin): `choose_head` asserts
  `seeds, "mined head pool empty for <composers> — a vocab bug, not a fallback
  (L021); mine more heads, never enumerate"` *(melody_head.py)*. Never silently fall
  through to enumeration.
- **YAML hostile**: the mined-vocab loader (`melody_head._seed` / `_load_pool`)
  asserts every field of the external mined YAML; no try/catch; asserts not `raise`.
- **A007 DRY**: reuse `plan_spine` / `plan_harmonic_grid` /
  `plan_figuration_progression` / `_phrase_rhythm` / `_nearest_chord_tone` /
  `_walk_melody_pitches` / `spell_and_emit`; build no parallel utilities.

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
   gated on the operator's ear. The #0118 gesture-figure discriminator is `open`,
   validated as a *method* only: research-only code (`src/corpus/research/validate_method2.py`,
   Deliverable 1 to promote it = undone), no pytest fixtures, not wired into any
   pipeline. Crucially it is **corpus-vs-corpus** (needs ~30+ pieces/composer for
   centroids) — it **cannot score a single piece**. The only single-piece tool
   (`tools/bach_ruler.py`) is **order-blind** (marginal interval/pitch/duration
   histograms), so it would pass a directionless line with Bach-like statistics — the
   opposite of what we need. So: **pure ear for stage 1**; the ruler is a **stage-2
   batch instrument** (serenda-corpus vs Bach), gated behind its own Deliverable 1
   (promote to a tool + wire the 3 falsification fixtures as pytest). The bottleneck
   for stage 1 is audition bandwidth, not code.
2. **Head vocabulary — now mined, not hand-authored.** The original thin
   hand-authored 3/4 pool is retired: `choose_head` *(melody_head.py)* draws from the
   **mined per-composer pools** (`src/corpus/vocab/<composer>_gestures.yaml`, unioned
   over `MELODY_HEAD_COMPOSERS`), filtered to diatonic heads with reach ≤
   `_HEAD_REACH_CAP = 5`. The draw is not metre-gated (mined heads are
   budget-agnostic); it prefers a head whose mined habitat matches the piece mode.
   Residual gaps: chromatic heads are skipped entirely (chromatic-head support is a
   later enhancement), and the pool tuning / inter-piece variety remain open ear
   items.
3. **Bass tuning against the new melodies remains an ear item.** The core derives
   its own consonant bass (`melody_core.melody_bass.derive_bass`), following the bass
   twin of the global contour (`variant.bass_targets`) and seated in its planning
   band. New gesture-driven melodies (wider leaps, different contours) may still
   stress it; bass-derivation *tuning* is a stage-3 ear item.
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
- **3/4 coverage**: RESOLVED → **start simple** (proceed on the 4 curated 3/4 heads,
  accept inter-piece sameness for stage 1). **Superseded by the build**: the
  hand-authored vocabulary was retired for the **mined per-composer head pools**
  (`choose_head`, §10 gap #2); the head is no longer metre-gated.
- **Ruler triage (#0118)**: RESOLVED → **pure ear for stage 1**. The #0118 ruler is
  `open`/research-only, untested (no pytest), unwired, and **corpus-vs-corpus, not a
  single-piece scorer** (the one single-piece tool, `bach_ruler.py`, is order-blind).
  Deferred to a **stage-2 batch instrument** behind its own Deliverable 1 (promote
  `validate_method2.py` to a tool + wire the 3 falsification fixtures as pytest).
