# harmony

The **harmonic function of each diatonic root degree** (A003: rules are data). One file,
`functions.yaml`, giving per mode the Roman-numeral name and the T/PD/D function of every scale
degree. Loaded by `src/planner/harmonic_planner_functions.py` (`_load_function_table`, cached),
and read by the resolve pass (`harmonic_planner_resolve`) to name each harmonic slot's chord.
The loader validates the table defensively and asserts every function against the closed set.

## `functions.yaml`

Two top-level keys, `major` and `minor` — both **required** (the loader asserts each mode is
present). Under each, the seven diatonic root **degrees** `1..7` (every degree required), each
mapping to:

- `numeral` — str. The diatonic Roman numeral name of the triad on that degree (`I`, `ii`,
  `iii`, `IV`, `V`, `vi`, `vii` in major; `i`, `ii`, `III`, `iv`, `v`, `VI`, `VII` in minor).
  Carried onto the resolved slot as its `numeral`.
- `function` — str, one of the closed set `HARMONIC_FUNCTIONS` = `{T, PD, D}` (tonic,
  pre-dominant, dominant). The load asserts membership.

Current table: degrees 1/3/6 are `T`, 2/4 are `PD`, 5/7 are `D`, in both modes.

**Note the diatonic-name caveat.** The `numeral`/`function` here are the plain diatonic labels.
A `D`-function slot that actually **resolves** (a true cadence or a dominant preparation) is
upgraded by the planner to a genuine dominant chord — major third, numeral `V` — per
`v1_2_plan` OD-1/B2; the table itself does not encode that raise. So the minor `v`/`VII`
entries name the natural-minor diatonic chords, not the functional dominant the planner may
substitute.
