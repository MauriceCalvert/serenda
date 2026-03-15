# Spec: arc_planner.py

**Responsibility:** Build the DramaturgicArc — climax bar, tension curve,
register apices — from genre, total bars, affect, and scoring.

**File:** `arc_planner.py`
**Data:** `data/rhetoric/affects.yaml`, `data/rhetoric/tension_curves.yaml`

---

## Functions

### `plan_arc(genre: str, total_bars: int, affect: str, scoring: Scoring) -> DramaturgicArc`

Returns a DramaturgicArc.

**Climax bar:** `round(total_bars * 0.75)`. Clamped to
`[total_bars // 2, total_bars - 2]`.

**Tension curve:** piecewise linear, `total_bars` entries, index 0 = bar 1.
Three segments:
1. Bars 1 → climax: rises from 0.1 to 1.0.
2. Bars climax → (total_bars − 4): falls from 1.0 to 0.3.
3. Final 4 bars: falls from 0.3 to 0.05.

`affect` modifies the curve shape if it appears in `affects.yaml` and
has a `tension_modifier` field. If the affect is unknown or has no
modifier, the default curve above is used unchanged.

**Register apices:** For the instrument assigned to voice 0 (highest
voice), `register_apex_upper` is the pitch at the 80th percentile of
its sounding range:
`sounding_low + round(0.8 * (sounding_high - sounding_low))`.

For the instrument assigned to the highest-indexed voice (lowest voice),
`register_apex_lower` is the 60th percentile of its sounding range.

Raises `ValueError` if `total_bars < 8`.

### `tension_at(arc: DramaturgicArc, bar: int) -> float`

Returns `arc.tension_curve[bar - 1]`.
Raises `IndexError` if `bar < 1` or `bar > len(arc.tension_curve)`.

### `register_target(arc: DramaturgicArc, voice: int, bar: int,
                     scoring: Scoring, total_bars: int) -> tuple[int, int]`

Returns `(min_midi, max_midi)` for `voice` at `bar`, linearly
interpolated between:
- Bar 1: instrument mid-register (centre ± range/6).
- Climax bar: apex pitch (± 3 semitones).
- Bar total_bars: lower mid-register (centre − range/8 ± range/8).

Result is always within the instrument's sounding range and at least
7 semitones wide. Clamped if the interpolation would violate either
constraint.

---

## Tests

### `test_plan_arc_climax_bar`
For `total_bars=20`: assert `arc.climax_bar == 15`.

### `test_plan_arc_curve_length`
Assert `len(arc.tension_curve) == total_bars`.

### `test_plan_arc_curve_rises_to_climax`
Assert `arc.tension_curve[arc.climax_bar - 1] > arc.tension_curve[0]`.

### `test_plan_arc_curve_final_low`
Assert `arc.tension_curve[-1] <= 0.1`.

### `test_plan_arc_too_short`
Assert `plan_arc("invention", 4, "Freudigkeit", scoring)` raises
`ValueError`.

### `test_tension_at_bar_one`
Assert `tension_at(arc, 1) == arc.tension_curve[0]`.

### `test_tension_at_out_of_range`
Assert `tension_at(arc, 0)` raises `IndexError`.

### `test_register_target_within_range`
For every bar 1–total_bars, assert both elements of
`register_target(arc, 0, bar, scoring, total_bars)` are within the
sounding range of the voice-0 instrument.

### `test_register_target_min_width`
Assert `max_midi - min_midi >= 7` for every bar.
