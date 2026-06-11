# Spec: cadence_planner.py

**Responsibility:** Place cadences at key arrival points — intermediate
(HC, IAC) and final (PAC) alike. Specify type and suspension from the
tension curve. All cadences are rendered as formulaic stamps by
`cadence_renderer.py`; v1 has no separate closing generator (the
`formal_section_generators.md` design this spec once deferred to was
never written).

**File:** `cadence_planner.py`
**Data:** `data/cadences/templates.yaml`

---

## Functions

### `plan_cadences(key_journey: list[tuple[int, str]], arc: DramaturgicArc, total_bars: int, bar_length: Fraction, scoring: Scoring, templates_path: Path, inversion_interval: int) -> list[CadenceSpec]`

Returns one CadenceSpec per key arrival plus the final cadence.

Rules:
- Final cadence: PAC, resolution bar = `total_bars`, consuming 2 bars.
  (An earlier draft said `total_bars - 1`, which leaves the last bar
  uncovered and contradicts formal_plan.als NoGaps.)
- Intermediate cadences: resolution bar = 1 bar before the next key
  area's start bar (the 2-bar cadence then occupies the two bars
  preceding the arrival). E.g. if the next area starts at bar 12,
  resolution falls at bar 11.
- A computed intermediate cadence whose resolution bar equals
  `total_bars - 1` is merged with the final cadence (no duplicate).
- `cadence_type_for` determines the type from tension and structural
  weight.
- `suspension_for` determines the suspension from tension and
  inversion distance (PR-021: no 4-3 at Jv = -7).
- Bars consumed: PAC, IAC, and DC cadences consume 2 bars (bars = 2).
  HC cadences consume 1 bar (bars = 1).
- local_key for each CadenceSpec: the key active at the resolution bar —
  the last entry in key_journey whose bar <= resolution_bar.
- **Octave assignment:** For each CadenceSpec, load `templates.yaml`,
  look up the degree sequence for each voice in this cadence type and
  metre, and call `entry_planner.assign_octaves(degrees, local_key,
  arc_planner.register_target(arc, voice, bar - spec.bars + 1, ...))`
  for each voice. Set `spec.octaves[voice]` to the result. The metre
  string is derived from `bar_length` as `f"{int(bar_length * 4)}/4"`
  (multiply by 4 to convert from whole-note units to crotchet count;
  e.g. `Fraction(1)` → `"4/4"`, `Fraction(3, 4)` → `"3/4"`). `plan_cadences`
  receives `arc: DramaturgicArc` and `scoring: Scoring` as additional
  parameters for this purpose (see signature update below).

**Overlap handling:** If two cadences would have overlapping bar ranges
(two key arrivals fewer than 3 bars apart), the earlier arrival is
demoted: it is dropped from the cadence sequence and its key area is
treated as a passing modulation with no cadence. A warning is logged
via the logging module naming the dropped arrival and its bar. This
is not an error; it is a foreseeable consequence of arc proportions
for shorter pieces. Do not raise.

### `cadence_type_for(tension: float, structural_weight: str) -> str`

| structural_weight | tension          | type  |
|---|---|---|
| "final"           | any              | "PAC" |
| "major"           | >= 0.75          | "DC"  |
| "major"           | 0.6 <= t < 0.75  | "PAC" |
| "major"           | 0.3 <= t < 0.6   | "IAC" |
| "major"           | < 0.3            | "HC"  |
| "minor"           | >= 0.75          | "DC"  |
| "minor"           | < 0.75           | "HC"  |

The DC rows: a peak-tension arrival refuses to close. v1.1 item 4
added the major row; v1.3 item 9 (operator: resolve) the minor row —
bass 5 -> 6 lands on the natural submediant, the classic deception in
minor. Final cadences carry weight "final" and are always PAC.

### Cadence budget (v1.3 item 2, OD-2 ruling)

Interior cadences are capped at `cadence_budget(total_bars)` =
`max(1, total_bars // CADENCE_BUDGET_BARS_PER)` (divisor 10: 3 for a
34-bar invention, 3-4 across the seed-varied 30-40 range). Arrivals
beyond the budget become PASSING MODULATIONS — lowest tension demotes
first — with no stamp and no entry after them: the key changes inside
the running episode (key_at_bar still switches at the arrival; the
grid, the renderers and the checker all follow it). Each demotion is
traced (`L2 Cadence bar N ... demoted: passing modulation`). Bach's
inventions modulate more than they close; before v1.3 every arrival
earned a stamp and the middle of every piece was a stamp-entry-stamp
treadmill (third listening, observation 2).

### `template_for(cadence_type: str, tension: float, is_final: bool) -> str`

PAC templates vary with the moment (v1.1 item 3c; thresholds in
common/constants.py): a peak-tension intermediate PAC stamps
`cadenza_doppia`, a hot final close `cadenza_trillata`, otherwise
`cadenza_composta`. Non-PAC types keep their base template. The chosen
name is stored on `CadenceSpec.template` so planner octave assignment
and the renderer agree; all selected templates span 2 bars.

"major" = principal key arrival to a major key (tonic, dominant).
"minor" = arrival to a minor key, or a secondary or passing arrival.

Note: "minor"-weight arrivals below the DC threshold produce HC.
This covers all arrivals to a minor key (including the relative minor,
which is a principal structural area but receives "minor" weight because
its mode is minor) and all secondary or passing arrivals. The tension
curve reaches them only through the DC row (v1.3 item 9).

### `suspension_for(tension: float, inversion_interval: int) -> str | None`

| tension          | result (default) | result at Jv = -7 |
|---|---|---|
| >= 0.7           | "4-3"            | "7-6" (PR-021)    |
| 0.4 <= t < 0.7   | "7-6"            | "7-6"             |
| < 0.4            | None             | None              |

**Invertibility constraint (PR-021, PR-032):** At Jv = -7 (invertible
counterpoint at the octave, `inversion_interval == 7`), 4-3 suspensions
are forbidden because they invert to a resolution moving toward a more
dissonant interval. When `inversion_interval == 7` and tension >= 0.7,
fall back to "7-6" instead of "4-3". At Jv = -9 and Jv = -11, "4-3" is
permitted. The `inversion_interval` parameter is read from the
`SubjectPair` passed to `plan_cadences`.

Note: the 0.4 boundary is not aligned with the treatment boundaries in
`entry_planner` (which are at 0.3, 0.5, 0.7). Consequently, in the
tension range 0.3–0.4, `treatment_for` returns "fragmentation" but
`suspension_for` returns None. This means fragmentation entries near
the lower development boundary are followed by cadences with no
suspension. This is musically acceptable — a fragmentation passage is
a moment of dissolution and a bare cadence fits — but the asymmetry is
deliberate and should not be "fixed" by aligning the boundary, which
would produce a 7-6 suspension in an already sparse texture.

### `cadence_bar_range(spec: CadenceSpec) -> range`

Returns the bars consumed by this cadence.
For a 2-bar cadence with resolution at bar `b`: `range(b - 1, b + 1)`.
For a 1-bar HC: `range(b, b + 1)`.

---

## Design Decisions

**Dominant-cadence type varies with one-bar rounding shifts.** For a
22-bar invention, the dominant key area starts at approximately bar 8.
The tension at bar 8 is roughly 0.55 (IAC region); a one-bar shift tips
it to 0.60 (PAC region). Both outcomes are structurally and musically
valid. The system accepts this: when the arc is doing its job, IAC vs
PAC at the dominant reflects the actual tension level at that bar and
is a correct musical choice, not an error. No fix is required.

---

## Tests

### `test_plan_cadences_final_is_pac`
Assert the last CadenceSpec has `cadence_type == "PAC"` and
`bar == total_bars - 1`.

### `test_plan_cadences_count`
For a 3-area key journey: assert the result has 3 CadenceSpecs.

### `test_plan_cadences_no_overlap`
Assert no two CadenceSpecs in the result have overlapping bar ranges.

### `test_plan_cadences_close_arrivals_merges`
Assert that when two key arrivals are 2 bars apart, `plan_cadences`
returns one fewer CadenceSpec (not a ValueError), and logs a warning.

### `test_cadence_type_final`
Assert `cadence_type_for(0.1, "final") == "PAC"`.

### `test_cadence_type_major_high`
Assert `cadence_type_for(0.8, "major") == "PAC"`.

### `test_cadence_type_major_mid`
Assert `cadence_type_for(0.45, "major") == "IAC"`.

### `test_cadence_type_major_low`
Assert `cadence_type_for(0.2, "major") == "HC"`.

### `test_cadence_type_minor`
Assert `cadence_type_for(0.9, "minor") == "DC"` and
`cadence_type_for(0.5, "minor") == "HC"` (v1.3 item 9).

### `test_suspension_high`
Assert `suspension_for(0.8, 9) == "4-3"` (4-3 permitted at Jv = -9).

### `test_suspension_high_jv7_fallback`
Assert `suspension_for(0.8, 7) == "7-6"` (4-3 forbidden at Jv = -7,
falls back to 7-6 per PR-021).

### `test_suspension_mid`
Assert `suspension_for(0.5, 7) == "7-6"`.

### `test_suspension_low`
Assert `suspension_for(0.3, 7)` is None.
