# melody_design — complete design (the how)

Frozen design + interfaces for the melody core (E001/E002). Intent in
[melody_core](melody_core.md); decisions in [melody_decisions](melody_decisions.md);
build order in [melody_implementation_plan](melody_implementation_plan.md).

## 1. Scope and non-goals

**In scope:** a goal-directed monophonic melody generator, hosted inside the `periodic`
composition model, seeded by MINED per-composer head-gestures, producing a soprano line over the
periodic harmonic spine; the existing bass-derivation makes the second voice.

**Non-goals (deferred, not deleted):** the real/tonal answer, imitative entry scheduling,
stretto/inversion, the fugue. No new rendering, engraving, or mix code — all reused.

## 2. Host architecture and the seam

The melody core replaces only the **soprano-melody stage** of `render_gait`. Everything
around it is reused unchanged:

- `PeriodicModel.plan_spine(...)` — binary I->V || V->I, medial PAC in the dominant at the
  midpoint, final PAC in tonic. **Gated on `PERIODIC_USE_MELODY_CORE`** (periodic.py:113-180):
  ON, the core gets the full key shift — a 4-waypoint `key_journey` that holds the dominant
  *through* the development half (it opens in V and stays there into its middle), returning to
  the tonic before the final cadence, so the second half is genuinely in V. OFF keeps the legacy
  3-waypoint journey (dominant only at the medial cadence).
- `plan_figuration_progression(span_bars, cycle)` -> per-span root-degree progression.
- `plan_harmonic_grid(...)` -> the authoritative per-bar functional grid (the **shared spine**).
- `GaitVariant` draw (`peak_fraction`, `peak_steps`, motif/rhythm/cadence ranks).
- `_gait_bass_pos(...)` -> consonant, parallel-clean bass below each melody note (**stage 3**).
- `spell_and_emit(...)` -> raw -> engraved `Note`s.

**The single swap point** — `PeriodicModel.render_body` (periodic.py:310-342), inside the
per-span loop:

```python
for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
    if PERIODIC_USE_MELODY_CORE:
        from figuration.melody_core import render_melody_core   # lazy import; OFF = byte-identical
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

## 3. Frozen interfaces (E002)

The public entry mirrors `render_gait` exactly so nothing downstream changes:

```python
def render_melody_core(*, spec: FigurationSpec, scoring: Scoring,
                       bar_length: Fraction, metre: tuple[int, int],
                       harmonic_grid: HarmonicGrid) -> list[Note]: ...
```

Internal stage interfaces (each a pure function; A008 functional core):

```python
# head: draw a mined head-gesture for this span's opening (chromatic + reach filtered, mode-preferred)
def choose_head(*, brief: ResolvedBrief, span_bars: int, bl: Fraction,
                rng: random.Random) -> GestureSeed: ...   # asserts pool non-empty (L021)

# tonal plane: structural goal pitches computed from the budget (D005)
def goal_skeleton(*, grid: HarmonicGrid, span: FigurationSpec, variant: GaitVariant,
                  bl: Fraction) -> list[GoalNote]: ...     # peak / turns / cadence degree

# rhythm plane: per-bar rhythm from the budget + the head's character (decoupled)
def rhythm_plane(*, span: FigurationSpec, variant: GaitVariant, metre: tuple[int, int],
                 bl: Fraction) -> list[list[Fraction]]: ...

# fill: connect successive goals by stepwise / head-idiom motion, chord tones on strong beats
def fill_line(*, head: GestureSeed, goals: list[GoalNote], rhythm: list[list[Fraction]],
              grid: HarmonicGrid, span: FigurationSpec) -> list[RawNote]: ...
```

`GoalNote` and `RawNote` are new frozen dataclasses (L022); `GestureSeed` is the existing
`{name, intervals, durations, minor_affinity}`. The head pool is no longer the hand-authored
`gesture_seeds` API — `choose_head` loads the MINED per-composer vocab directly (see §3.1 item 1).
An interface change here is a documented event (E002): update this section in the same commit.

### 3.1 As built — E002 refinements (stage 0, 2026-06-29; trajectory + key shift, 2026-06-30)

The sketch above was not buildable as literally written; the refinements made when the
interfaces were frozen, and the register/contour rework that followed, are recorded here (E002):

1. **The head is drawn in the PLANNER, not the executor.** `render_melody_core` cannot supply
   `brief`/`rng` to `choose_head`, and drawing an RNG inside the executor would break A005
   ("no RNG in the realisation layer"). So `choose_head(*, brief, span_bars, bl, rng)` keeps its
   signature and is invoked in `PeriodicModel.build_sections` (where `content_rng` lives), gated
   by `PERIODIC_USE_MELODY_CORE` so the OFF path draws nothing extra and stays byte-identical.
   The chosen head is carried to the executor on `GaitVariant` as **primitive fields**
   (`head_name: str`, `head_intervals: tuple[int, ...]`, `head_durations: tuple[Fraction, ...]`),
   NOT a `GestureSeed` — `common.domain` cannot import `subject_generator.gestures`, which imports
   `domain` (a cycle). `render_melody_core` reconstructs the `GestureSeed` from those fields.
   Both PUBLIC signatures (`render_melody_core`, `choose_head`) are therefore unchanged.
   `choose_head` draws from the MINED per-composer vocab (no longer the hand-authored
   `gesture_seeds`): it unions the `gestures/vocab/<composer>_gestures.yaml` pools over
   `MELODY_HEAD_COMPOSERS`, drops chromatic heads and heads reaching past `_HEAD_REACH_CAP`,
   prefers the heads whose mined mode-habitat matches the piece mode, and draws one uniformly
   from that congruent pool.

2. **`goal_skeleton` / `fill_line` take a `MelodyFrame`.** Neither can resolve in-compass MIDI
   without the per-bar key frame + instrument ranges; the core computes a frozen `MelodyFrame`
   (`start_bar, bar_length, metre, local_keys, mel_base, bass_base, mel_low, mel_high`) once via
   `build_frame(...)` and passes it (A007: neither recomputes it). The as-built signatures gain
   `frame: MelodyFrame`. `goal_skeleton`'s `grid`/`bl` and `fill_line`'s `grid` are retained but
   reserved for the stage-2 grid-read cadential goal.

3. **`__init__` stays empty (L018); a sixth module `melody_bass.py`.** The seam imports the full
   path `from figuration.melody_core.melody_core import render_melody_core` rather than relying on
   an `__init__` re-export (L018 forbids a non-empty `__init__`). The inherited-bass loop
   (`derive_bass`, reusing `_gait_bass_pos` + the seam veto) is its own module so every module
   stays under M008; stage 3 is where it is tuned and unified with `render_gait`'s loop (gap G2).

4. **The register/contour is a planner-laid GLOBAL trajectory; the per-bar arch and the
   development transpose are retired (2026-06-30).** `build_frame` no longer argmins each bar's
   base to the fixed `GAIT_MELODY_TARGET_MIDI` (that per-bar re-pin to ~G4 was the operator's
   "return to the norm" that capped the knobs). Instead the planner (`build_sections`) lays per-bar
   register targets UP FRONT via `plan_register_trajectory` -> `GaitVariant.register_targets`
   (melody) + `bass_targets` (its twin), tracing the piece's GLOBAL contour; `build_frame` seats
   each bar's chord root at the octave nearest its planned target, and the `goal_skeleton` anchor
   IS that planned base (no per-bar contour offset). `plan_register_trajectory` swings the contour
   only `_CONTOUR_AMPLITUDE_FRAC = 1/3` of the realizable band, leaving room for `register_offset`
   to shift the centre, so the contour and register knobs are independent. This **retires**
   `gait_renderer`'s per-bar `_arch_offset`/`_contour_offset` deviation (a reset-to-base arch) and
   the per-span 2nd-half `_DEV_TRANSPOSE` (a +fifth register lift): the global contour + the key
   shift (item 5) replace them. (`_arch_offset` still serves the OFF legacy gait.) Born-in-compass
   is now structural: every generator carries `common.range_guard.assert_in_range` at its single
   exit (`render_melody_core` asserts at its one exit), and the illegal `_into_compass` octave-fold
   is removed — the line is seated in register by construction, never folded after the fact
   (operator law; L003/L025/D008).

5. **Five seed-drawn knobs, each with a falsifiable test (`tests/melody_core_test.py`).**
   *contour* (`GAIT_CONTOURS` arch/rising/falling/valley; the global trajectory net-displaces —
   `check_contour_varies`); *register* (`GAIT_REGISTER_OFFSETS` shift the trajectory centre —
   `check_register_varies`); *harmony* (the 5 `GAIT_PROGRESSION_CYCLES` — `check_harmony_varies`);
   *density* (`GaitVariant.density` from `GAIT_DENSITY_CHOICES (2,3,4,6)`; `rhythm_plane` over the
   wider `GAIT_MELODY_CORE_COUNT_RANGE (2,6)` filters cells to that note count, sparse<->busy; the
   OFF gait keeps `GAIT_MOTIF_COUNT_RANGE (3,4)` — `check_density_varies`); *cadence* (seeded
   medial type/tells per slot — `check_cadence_varies`). The **binary key shift** is the sixth
   structural difference: `plan_spine` (gated) gives the core the full I->V || V->I motion so the
   development half genuinely sounds in V (`check_development_half_differs_from_opening`). Born-in-
   compass and the OFF byte-identity are themselves guarded by falsifiable tests
   (`check_melody_core_is_born_in_compass`, `check_range_assert_rejects_out_of_compass`,
   `check_off_path_is_byte_identical_to_golden`).

## 4. The algorithm (goal-directed, two decoupled planes)

Per span `fg`, given the grid slice, bar range, metre (3/4), `GaitVariant`, instrument ranges:

1. **Head.** `choose_head` (`melody_head.choose_head`) draws a head from the MINED per-composer
   pools (`gestures/vocab/<composer>_gestures.yaml`, unioned over `MELODY_HEAD_COMPOSERS`),
   preferring the piece mode's habitat; its signed intervals + rhythm are the phrase's primary
   motif. Chromatic heads are skipped (the core walks diatonic positions) and heads whose reach
   exceeds `_HEAD_REACH_CAP = 5` diatonic steps are excluded — an octave-lurch head cannot share
   the register, so the head is **born in compass by gesture SELECTION**, not a post-hoc fix.
   Empty pool -> assert/throw (L021; never enumerate).
2. **Register frame** (`build_frame` -> `MelodyFrame`) — each bar's melody base is the bar's chord
   root seated at the octave **nearest the planner's pre-computed register target for that absolute
   bar** (`variant.register_targets`, the global contour laid down in `build_sections`), with the
   head's reach + `_SNAP_CUSHION` reserved so the realised line is born in compass. The bass twin
   follows the same global contour in its own band (`variant.bass_targets`). There is no per-bar
   re-pin to a fixed centre.
3. **Tonal-plane goal skeleton** (`goal_skeleton`) — each bar's anchor IS its planned register
   base (the chord root on the global contour); the head sequences off the anchor and the final
   bar settles to the cadence. The contour is carried in the base itself, so a rising/falling
   piece **net-displaces** rather than returning to a fixed norm. (`grid`/`bl`/`variant` are
   reserved for the stage-2 grid-read cadential goal.)
4. **Rhythm plane** (`rhythm_plane`) — per-bar rhythm from the bar budget over the WIDER
   melody-core cell-count band (`GAIT_MELODY_CORE_COUNT_RANGE = (2, 6)`), honouring the variant's
   seed-drawn `density` so two seeds differ sparse-vs-busy; decoupled from the tonal plane.
5. **Idiom fill** (`fill_line`) — the head's interval shape is RESTATED from each bar's anchor
   (the head pervades every bar, not just bar 0), chord tones on strong beats, the final bar a
   settling walk to its cadential goal; enforce **asymmetry** (D006: no palindrome).
6. **Emit + inherited bass + spell.** Raw melody notes -> `derive_bass` (reusing `_gait_bass_pos`,
   stage 3) -> `spell_and_emit`, through the **single-exit `assert_in_range` born-in-compass guard**
   (operator law; L003/L025/D008): every emitted note must sound within its voice instrument's
   range — a failure is a register bug, fixed at source, never folded.

Because `plan_harmonic_grid` fixes the harmony **up front**, the melody is composed to a
guaranteed-coherent spine; this sidesteps the "harmony-blind monophony meanders" failure mode
entirely (see gap G4).

## 5. Determinism and laws

- **A005** seeded `content_rng` + a reserved salt for the core's draws; sorted iteration over
  gestures; one RNG draw per degree-of-freedom; deterministic engraving.
- **D005** goal skeleton + rhythm computed from the bar budget; **no variant tables**.
- **D006** asymmetry asserted on the constructed line.
- **L021** empty gesture pool throws at source; no degrading fallback.
- **YAML** the mined vocab is treated as faulty external data: `melody_head._load_pool`/`_seed`/
  `_minor_affinity` assert every field (non-empty mapping, `intervals_raw`/`rhythm` lists, habitat
  shape) before use; no try/catch (L001); asserts not raise.
- **Born-in-compass** `render_melody_core` exits through `assert_in_range` (L003/L025/D008); no
  octave-fold/clamp — the line is seated in register by construction.
- **A007** reuse spine/grid/bass/spell/gesture machinery; build no parallel utilities.

## 6. Module decomposition (M008: each <= 80 SLOC, <= 30 SLOC/function)

New package `src/figuration/melody_core/` (flat, lazy-imported):

| Module | Role |
|--------|------|
| `melody_core.py` | `render_melody_core` orchestrator (read head -> frame -> skeleton -> rhythm -> fill -> bass -> emit), closed by the single-exit `assert_in_range` guard |
| `melody_head.py` | `choose_head` (loads the MINED per-composer vocab, chromatic + `_HEAD_REACH_CAP` filters, mode-habitat preference, non-empty assert; called in the planner) |
| `melody_skeleton.py` | `build_frame` + `MelodyFrame`, `goal_skeleton` + `GoalNote`, `arch_peak_bar`; the planner's register helpers `plan_register_trajectory`, `head_reach`, `melody_register_band` |
| `melody_rhythm.py` | `rhythm_plane` (per-bar rhythm over the wider `GAIT_MELODY_CORE_COUNT_RANGE`, honouring the variant's seed-drawn `density`; reuses the gait `_phrase_rhythm` cell machinery) |
| `melody_fill.py` | `fill_line` (head sequenced from each bar's anchor + final-bar settling walk) + `RawNote`, `is_palindrome`/`assert_asymmetric` |
| `melody_bass.py` | `derive_bass` (inherited consonant bass, reuses `_gait_bass_pos` + seam veto) — E002 sixth module |

Bass-derivation, spelling, spine, grid, `GaitVariant`, the gait cell machinery (`_phrase_rhythm`,
`_gait_bass_pos`), and the `assert_in_range` guard are **imported**, not re-implemented. The
compile constant `PERIODIC_USE_MELODY_CORE` (env `SERENDA_PERIODIC_MELODY_CORE`, default `False`)
lives in `common/constants.py`; **every** melody-core path — `plan_spine`'s key shift,
`build_sections`' head/contour/register/density draws and trajectory, the lazy-imported render
package — is gated by it, so the OFF corpus is **byte-identical**.

## 7. Fugue-reachability guardrail

The core's contract is voice-agnostic (D011): "a melodic line over a harmonic grid, reaching a
goal skeleton, opened by a head." The role (minuet soprano now; fugue subject later) is a
different budget + grid + cadence goal, not a baked-in branch. Therefore `choose_head` /
`goal_skeleton` / `fill_line` take grid + budget as inputs and must not assume "minuet." No
answer/entry/imitation code is written now.

## 8. Honest gaps + resolution paths (D14: no loose deferral)

- **G1 thin head coverage** — *resolved:* the hand-authored 3/4-filtered pool (4 of 23 heads) is
  retired for the MINED per-composer vocab (`gestures/vocab/<composer>_gestures.yaml`, unioned over
  `MELODY_HEAD_COMPOSERS`), so opening variety is no longer the bottleneck. Residual: chromatic
  heads are skipped (the core walks diatonic positions) — chromatic-head support is a later
  enhancement, and heads reaching past `_HEAD_REACH_CAP` are excluded to stay born-in-compass.
- **G2 inherited bass tuned to old gait melodies** — new gesture-driven melodies may stress
  `_gait_bass_pos`. *Resolution path:* stage 3 validates/tunes the bass against the new melodies
  (see implementation plan), tracked as the stage-3 gate.
- **G3 no automated "nice" oracle** — stages 1-2 gated on the operator's ear. *Resolution path:*
  the #0118 ruler as a stage-2 batch instrument behind its Deliverable 1 (decision C7).
- **G4 harmony leads, melody follows** (grid fixed first) — a deviation from the pure
  "melody implies harmony" ideal that removes the meander risk. *Resolution path:* accepted for
  the walk; revisit if the ear finds the line harmonically straitjacketed (would require the
  melody to influence the grid, a stage-2+ change).
- **G5 periodic grammar will not transfer to the fugue** — only the melody *core* does.
  *Resolution path:* the fugue gets its own decoupled entry/answer assembly later (section 7).
