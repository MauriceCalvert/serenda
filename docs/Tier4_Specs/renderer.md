# Spec: renderer.py

> **MODULE ABSENT (corrected 2026-09-15).** No `renderer.py`, `Renderer` class,
> `validate_render` or `_bar_onset` exists in `src/`. The sections it dispatched are rendered
> from `src/driver.py` (`compose`) via `src/driver_pipeline.py` (`_render_cadences` →
> `render_cadence`; `stamp_notes` → the model's entry stamps; `_render_episodes`, which writes the
> episodes realised at plan time by `planner.episode_lines` in time order) and from
> `src/composition_model/imitative.py` (`render_entry`); the renderers themselves are
> `src/entry/entry_renderer.py`, `src/episode/episode_renderer.py` and
> `src/cadence/cadence_render_pipeline.py`. Kept for history.

**Responsibility:** Top-level Realisation layer orchestrator. Takes a
FormalPlan and produces a complete sorted Note list by dispatching each
section to the appropriate renderer. No musical decisions.

**File:** `renderer.py`

---

## Class: Renderer

### `Renderer.__init__(self, data_dir: Path)`

Instantiates private `EntryRenderer`, `EpisodeRenderer`,
`CadenceRenderer`, and `PedalRenderer`. `data_dir` is passed to those
that load data files (`CadenceRenderer` needs `templates.yaml`;
`EpisodeRenderer` needs `diminutions.yaml`).

### `Renderer.render(self, plan: FormalPlan, pair: SubjectPair, scoring: Scoring, tempo: int) -> list[Note]`

Iterates all sections in bar order and dispatches each to the correct
renderer. Returns notes sorted by `(onset, voice)`.

Steps:
1. Assert `plan.coverage_validated`, raising `AssertionError` with a
   message naming the plan's genre and total_bars if False. A plan with
   `coverage_validated=False` has not been through `_validate_coverage`
   and may produce overlapping or uncovered bars. The renderer does not
   re-validate coverage; that is the planner's responsibility (D002).
2. Merge `plan.entries`, `plan.episodes`, and `plan.cadences` into a
   single list sorted by start bar.
3. Initialise `span_notes: list[list[Note]] = []` to hold the rendered
   notes for each section in bar order (used by the cross-section checks
   in step 5).
4. For each section:
   - `EntrySpec` → `self._entry_renderer.render_entry(spec, pair, scoring, is_answer)`
   - `EpisodeSpec` → `self._episode_renderer.render_episode(spec, pair, scoring, plan.bar_length)`
   - `CadenceSpec` → `render_cadence(spec, brief.metre, templates_path, plan.harmonic_grid,
     scoring)` — the live signature, `cadence.cadence_render_pipeline.render_cadence`
     (`src/cadence/cadence_render_pipeline.py:293`), where `harmonic_grid` and `scoring`
     both default to `None`. `src/cadence/cadence_renderer.py` is the M008 facade whose own
     `render_cadence` (the public entry, adding `homes: PartHomes = NO_HOMES`) dispatches a
     retrieved final to `cadence_gesture_render.render_retrieved` and every other cadence
     to the pipeline's function (cadence_renderer.md). There is no `onset` argument and no `bar_length` argument: the
     cadence's window is `[spec.bar - spec.bars + 1 .. spec.bar]`, derived inside the
     renderer from `metre`. (Corrected 2026-08-05 — the previous line named a signature
     that matched no live function.)
   - `PedalSpec` → `self._pedal_renderer.render_pedal(...)` — raises
     `NotImplementedError` until `PedalSpec` is added to FormalPlan.
   Append the section's note list to `span_notes`.
5. Cross-boundary checks (S03, S05): after all sections have been
   rendered, iterate adjacent section pairs `(span_notes[N], span_notes[N+1])`.
   - **S03 — false relation:** For each voice, find the last note of
     section N and the first note of section N+1 (by onset). Compute
     `abs(pitch_b - pitch_a) % 12`. If the result equals 1 (chromatic
     semitone inflection), log a WARNING naming the voice, the bar
     boundary, and the two pitches.
   - **S05 — cross-section parallel:** For each ordered pair of voices
     (i, j), take the last note of each voice in section N and the
     first note in section N+1. If both voices move in the same
     direction (up or down) from section N to section N+1, and the
     vertical interval between voice i and voice j in section N+1 is
     a perfect fifth (7 semitones mod 12) or octave (0 semitones mod
     12), log a WARNING naming the voices, the bar boundary, and the
     four pitches.
   Neither check raises; the renderer has no authority to reject a
   valid FormalPlan.
6. `validate_render(all_notes, plan, scoring)`.
7. Return `sorted(all_notes, key=lambda n: (n.onset, n.voice))`.

**`is_answer` logic:** The exposition is the contiguous leading run of
`treatment == "statement"` entries from bar 1. Within the exposition,
entry index 0 is subject (`is_answer=False`), index 1 is answer
(`is_answer=True`), alternating. Development and peroration entries are
never answers.

**`onset` for cadences:** `self._bar_onset(spec.bar - spec.bars + 1, plan.bar_length)`.

### `Renderer._bar_onset(self, bar: int, bar_length: Fraction) -> Fraction`

Returns `(bar - 1) * bar_length`.

### `validate_render(notes: list[Note], plan: FormalPlan, scoring: Scoring) -> None`

Raises `ValueError` if:
- Any note's voice is not in `scoring.assignments`.
- Any note's pitch is outside [0, 127].
- Any note has `duration <= Fraction(0)`.
- Any note has `onset >= plan.total_bars * plan.bar_length` (outside the
  piece boundary).

Does not raise on per-voice silence gaps (structurally valid in fugues).

---

## Preconditions

`render` asserts `plan.coverage_validated is True`. A manually constructed
`FormalPlan` with `coverage_validated=False` will cause the assert to
fire immediately, producing a clear diagnostic rather than silent
corruption downstream.

`PedalSpec` dispatch is stubbed to `raise NotImplementedError`. See
roadmap item in `workflow/todo.md`.

---

## Tests

### `test_render_returns_notes`
For a minimal valid FormalPlan: assert `render` returns a non-empty list.

### `test_render_sorted_by_onset_voice`
Assert notes are sorted by `(onset, voice)` ascending.

### `test_render_all_voices_present`
For a 2-voice plan: assert both voices appear in the result.

### `test_render_no_notes_outside_boundary`
Assert no note has `onset >= plan.total_bars * plan.bar_length`.

### `test_render_pitches_in_instrument_range`
For every note, assert `pitch_in_range(scoring.assignments[note.voice],
note.pitch)` is True.

### `test_render_unvalidated_plan_asserts`
Construct a FormalPlan with `coverage_validated=False`; assert
`render(plan, ...)` raises `AssertionError`.

### `test_bar_onset_bar_one`
Assert `_bar_onset(1, Fraction(1)) == Fraction(0)`.

### `test_bar_onset_bar_three`
Assert `_bar_onset(3, Fraction(1)) == Fraction(2)`.

### `test_validate_render_bad_voice`
Assert `validate_render` raises `ValueError` for an unknown voice index.

### `test_validate_render_note_beyond_boundary`
Assert `validate_render` raises `ValueError` for a note whose onset
equals `plan.total_bars * plan.bar_length`.

### `test_is_answer_alternates_in_exposition`
For a 2-voice invention exposition: assert entry indices 0 and 2 have
`is_answer=False` and index 1 has `is_answer=True`.

### `test_render_logs_false_relation_at_key_boundary`
Construct a FormalPlan with two adjacent sections where voice 0's last
note in section 1 is MIDI 60 (C4) and first note in section 2 is MIDI
61 (C#4). Assert that `render` emits a WARNING containing the voice
index and both pitches, and does not raise.

### `test_render_logs_cross_section_parallel_fifth`
Construct a FormalPlan with two adjacent sections where voice 0 moves
up from MIDI 64 to MIDI 67 and voice 1 moves up from MIDI 57 to MIDI
60 across the section boundary (both arrive on a perfect fifth, both
moving upward). Assert that `render` emits a WARNING containing both
voice indices and both arrival pitches, and does not raise.
