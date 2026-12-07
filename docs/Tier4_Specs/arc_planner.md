# Spec: arc_planner.py

**Responsibility:** Build the DramaturgicArc — climax bar, tension curve,
register apices — from a named tension-curve template and the scoring.

**File:** `src/planner/arc_planner.py`
**Data:** `data/rhetoric/tension_curves.yaml`

---

## Functions

### `plan_arc(total_bars: int, curve_name: str, scoring: Scoring) -> DramaturgicArc`

Returns a DramaturgicArc.

**Tension curve (v1_plan ruling 4):** curves are data, not code. The
named template from `tension_curves.yaml` — selected by the brief's
`tension_curve` field, defaulting to the affect's
`default_tension_curve` — is a list of `(position, tension)` control
points spanning positions 0.0..1.0. The per-bar curve has
`total_bars` entries; entry `i` (bar `i+1`) is the piecewise-linear
interpolation at normalised position `i / (total_bars - 1)`. The
earlier hardcoded three-segment curve and the `tension_modifier`
affect field are superseded by the templates.

**Climax bar:** the (first) bar of maximum tension in the sampled
curve.

**Register apices:** `register_apex` is a per-voice `dict[int, int]` -- for
EACH voice, the pitch at the 80th percentile of THAT voice's own instrument
planning band:
`planning_low() + round(0.8 * (planning_high() - planning_low()))`
(`voice_register_apex(inst)`, `REGISTER_APEX_FRACTION = 0.8`; shared with the
subject-draw register gate).
For a 2-voice scoring this is byte-identical to the former upper/lower pair
(voice 0 = the upper instrument, the lowest voice = the lower); for a stepped
N-voice consort every distinct instrument seats its own voice, so the voices
separate by their own compasses with no shared-body collapse
(`docs/Tier3_Design/register_authority.md` 6.8; the three-voice texture design's TV-3).

Asserts `total_bars >= MIN_ARC_BARS` (7: the toccata's shortest drawn opening, a 3-bar free line
and a 4-bar Adagio opening; every Form's own floor keeps it above this) and a well-formed curve template
(positions strictly ascending over 0.0..1.0, tensions in [0, 1]).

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

The interpolation reads the instrument's sounding range (centre and
span). The result is clamped into the instrument's PLANNING band
(`planning_low()` .. `planning_high()`: the tessitura floor and ceiling,
#0018 / v1_5 OD-C, when declared) and widened to at least
`MIN_REGISTER_WIDTH` (7) semitones, then asserted to be at least that
wide and inside the sounding range.

---

## Tests

Implemented in `tests/formal_planner_test.py`: arch-curve sampling and
climax position, curve bounds, unknown-curve rejection, tension_at
bounds, register_target in-range and minimum width for every bar and
voice.
