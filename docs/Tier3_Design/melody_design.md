# melody_design — complete design (the how)

Frozen design + interfaces for the melody core (E001/E002). Intent in
[melody_core](melody_core.md); decisions in [melody_decisions](melody_decisions.md);
build order in [melody_implementation_plan](melody_implementation_plan.md).

## 1. Scope and non-goals

**In scope:** a goal-directed monophonic melody generator, hosted inside the `periodic`
composition model, seeded by curated Bach head-gestures, producing a soprano line over the
periodic harmonic spine; the existing bass-derivation makes the second voice.

**Non-goals (deferred, not deleted):** the real/tonal answer, imitative entry scheduling,
stretto/inversion, the fugue. No new rendering, engraving, or mix code — all reused.

## 2. Host architecture and the seam

The melody core replaces only the **soprano-melody stage** of `render_gait`. Everything
around it is reused unchanged:

- `PeriodicModel.plan_spine(...)` — binary I->V || V->I, medial PAC in the dominant at the
  midpoint, final PAC in tonic. (periodic.py:108-132)
- `plan_figuration_progression(span_bars, cycle)` -> per-span root-degree progression.
- `plan_harmonic_grid(...)` -> the authoritative per-bar functional grid (the **shared spine**).
- `GaitVariant` draw (`peak_fraction`, `peak_steps`, motif/rhythm/cadence ranks).
- `_gait_bass_pos(...)` -> consonant, parallel-clean bass below each melody note (**stage 3**).
- `spell_and_emit(...)` -> raw -> engraved `Note`s.

**The single swap point** — `PeriodicModel.render_body` (periodic.py:228-250), inside the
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
# head: pick a curated head-gesture for this span's opening (3/4 filtered)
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
`{name, intervals, durations, minor_affinity}`; `gesture_seeds(brief, total_dur, length_bars,
bl, rng) -> list[GestureSeed]` is the existing API. An interface change here is a documented
event (E002): update this section in the same commit.

### 3.1 As built — E002 refinements (stage 0, 2026-06-29)

The sketch above was not buildable as literally written; three refinements were made when
the interfaces were frozen, and are recorded here (E002):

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
   `choose_head` also picks a **gesture uniformly** then an instantiation, so the opening varies
   across the curated vocabulary rather than collapsing onto the most-instantiated gesture.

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

## 4. The algorithm (goal-directed, two decoupled planes)

Per span `fg`, given the grid slice, bar range, metre (3/4), `GaitVariant`, instrument ranges:

1. **Head.** `choose_head` draws a curated 3/4 gesture; its signed intervals + rhythm are the
   phrase's primary motif (the characterful Bach DNA at the opening). Empty pool -> assert/throw
   (L021; never fall through to enumeration).
2. **Tonal-plane goal skeleton** (`goal_skeleton`) — computed from the budget (D005), never
   tabled: the phrase **peak** (position from `peak_fraction`, height from `peak_steps`), the
   **cadential goal** (the degree the grid demands at the span's cadence bar), and one or two
   interior **turning points**. These are the destinations the line must reach.
3. **Rhythm plane** (`rhythm_plane`) — per-bar rhythm from the bar budget + the head's rhythmic
   character; decoupled from the tonal plane.
4. **Idiom fill** (`fill_line`) — connect successive goals with stepwise / head-idiom motion,
   chord tones on strong beats, within a singable span; enforce **asymmetry** (D006: no
   palindrome / shifted-repeat).
5. **Emit + inherited bass + spell.** Raw melody notes -> existing `_gait_bass_pos` (stage 3)
   -> `spell_and_emit`.

Because `plan_harmonic_grid` fixes the harmony **up front**, the melody is composed to a
guaranteed-coherent spine; this sidesteps the "harmony-blind monophony meanders" failure mode
entirely (see gap G4).

## 5. Determinism and laws

- **A005** seeded `content_rng` + a reserved salt for the core's draws; sorted iteration over
  gestures; one RNG draw per degree-of-freedom; deterministic engraving.
- **D005** goal skeleton + rhythm computed from the bar budget; **no variant tables**.
- **D006** asymmetry asserted on the constructed line.
- **L021** empty gesture pool throws at source; no degrading fallback.
- **YAML** gesture data validated by the existing `load_head_gestures` assert-every-field
  discipline; no try/catch (L001); asserts not raise.
- **A007** reuse spine/grid/bass/spell/gesture machinery; build no parallel utilities.

## 6. Module decomposition (M008: each <= 80 SLOC, <= 30 SLOC/function)

New package `src/figuration/melody_core/` (flat, lazy-imported):

| Module | Role |
|--------|------|
| `melody_core.py` | `render_melody_core` orchestrator (read head -> frame -> skeleton -> rhythm -> fill -> bass -> emit) |
| `melody_head.py` | `choose_head` (consumes `gesture_seeds`, metre filter, non-empty assert; called in the planner) |
| `melody_skeleton.py` | `build_frame` + `MelodyFrame`, `goal_skeleton` + `GoalNote`, `arch_peak_bar` |
| `melody_rhythm.py` | `rhythm_plane` (per-bar rhythm from budget; reuses the gait cell machinery) |
| `melody_fill.py` | `fill_line` (head statement + chord-tone walk) + `RawNote`, `is_palindrome`/`assert_asymmetric` |
| `melody_bass.py` | `derive_bass` (inherited consonant bass, reuses `_gait_bass_pos` + seam veto) — E002 sixth module |

Bass-derivation, spelling, spine, grid, `GaitVariant`, `gesture_seeds` are **imported**, not
re-implemented. The compile constant `PERIODIC_USE_MELODY_CORE: bool = False` lives in
`common/constants.py` beside the `SEED_FORM_VARIES_*` knobs; the new package is lazy-imported
inside the `if` branch so OFF is byte-identical (the existing `minuet_C_42` guard pins it).

## 7. Fugue-reachability guardrail

The core's contract is voice-agnostic (D011): "a melodic line over a harmonic grid, reaching a
goal skeleton, opened by a head." The role (minuet soprano now; fugue subject later) is a
different budget + grid + cadence goal, not a baked-in branch. Therefore `choose_head` /
`goal_skeleton` / `fill_line` take grid + budget as inputs and must not assume "minuet." No
answer/entry/imitation code is written now.

## 8. Honest gaps + resolution paths (D14: no loose deferral)

- **G1 thin 3/4 coverage** (4 of 23 heads). *Resolution path:* accepted for stage 1 (decision C6);
  escalation = mine more 3/4 Bach heads before/at stage 2 if the ear wants more opening variety.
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
