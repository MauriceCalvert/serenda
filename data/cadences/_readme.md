# cadences

The **canonical cadence policy** (finding #0071; `docs/Tier3_Design/cadence_notes.md`). Two
files decide, on three orthogonal data-driven axes, how every cadence in a piece is chosen and
realised:

```
structure -> slot          (cadence_planner.assign_slot, by tension/role)
slot -> (strength, types)  (policy.by_position; the seeded variant picks the type)
type + strength + metre    -> template  (policy.realisation; the seeded variant picks the gesture)
```

`policy.yaml` holds the decision tables; `templates.yaml` holds the clausula shapes those
decisions name. The planner (`src/planner/cadence_planner.py`) owns the seed and where each
cadence sits (A005: RNG in the planner). `src/cadence/` loads, decides, and renders:
`cadence_policy_load.py` parses `policy.yaml` into a frozen `CadencePolicy` (defensively —
assume the YAML is faulty), `cadence_policy_select.py` runs the pure decisions, and
`cadence_template.py` / `cadence_renderer.py` stamp a chosen template into absolute-time Notes.
The enumeration names, the file paths, the seed salt and the two tension thresholds are code
constants in `src/common/constants_cadence.py` — only the tables are data (A003).

Cadence **strength** is inverse to distance from the end: only the final close is a full stop
(strength 5), interior joints are weakened (open, deceptive) so the music keeps moving.

## `policy.yaml`

### `authentic`

List of cadence types forming the V -> I family (`[PAC, IAC]`). Loaded as a `frozenset`. A tell
with `requires_authentic: true` and a realisation candidate that gates on the family test
membership here.

### `by_position` — slot -> `{strength, types}`

One entry per structural slot. `assign_slot` maps a cadence's role to a slot; this table then
gives its target strength and its permitted types.

- `strength` — int, validated to `[CADENCE_STRENGTH_MIN, CADENCE_STRENGTH_MAX]` = `[1, 5]`.
- `types` — non-empty ordered list of cadence types, in preference order. `cadence_for_slot`
  picks `types[variant % len(types)]`, so the same slot yields different types across seeds and
  positions. `PHRYGIAN` is filtered out first in **major** keys (it is the minor iv6 -> V close);
  every slot must therefore keep at least one non-PHRYGIAN option or the load asserts.

Slot names are a closed set (`CADENCE_SLOTS`): `final`, `double-bar`, `span-end`,
`phrase-extension`, `phrase-antecedent`, `coda`. The current file places `final` (5, `[PAC]`),
`double-bar` (4, `[IAC, PAC]`), `span-end` (4, `[PAC, IAC, PHRYGIAN]`), `phrase-extension`
(1, `[DC]`) and `phrase-antecedent` (2, `[HC, PHRYGIAN]`). `coda`/`PLAGAL` is a deliberately
absent P3 catalogue item — not in `CADENCE_TYPES`, so an entry would be inert cruft.

### `slots_by_model` — composition_model -> the slots its form exposes

The placement layer. `slots_for_model` reads it; a binary dance closes its halves and
antecedents, a fugue/prelude closes spans and lets interior joints stay open. Every listed slot
must be in `CADENCE_SLOTS`, and **every model must expose `final`** (every piece closes) or the
load asserts. Current keys: `imitative`, `figuration`, `periodic`.

### `tells` — period ornament -> attachment conditions

A tell fires (`cadence_tells`) when the cadence meets the gate. Each entry:

- `min_strength` — **required** int. The tell fires only at or above this strength.
- `requires_authentic` — bool, default `false`. If true, the cadence type must be in `authentic`.
- `requires_triple` — bool, default `false`. If true, the metre must be triple.

Current tells: `suspension-4-3` (min 3, authentic) sets the `CadenceSpec.suspension` field;
`cadential-trill` (min 5, authentic) selects a trill-bearing template; `hemiola` (min 5, triple)
is recorded and traced but does not yet reshape the stamp. Decoration tapers with strength: the
4-3 suspension reaches interiors, the trill and hemiola are final-only.

### `realisation` — type -> ordered realisation candidates

Where one type (e.g. a PAC) realises as several different gestures. Each candidate:

- `template` — **required.** Names a template in `templates.yaml`.
- `requires_tell` — optional str, default `None`. Candidate is kept only if that tell fired.
  Must name a defined tell (cross-validated).
- `min_strength` — int, default `CADENCE_STRENGTH_MIN` = `1`. Candidate needs at least this
  strength.
- `requires_final` — bool, default `false`. Reachable **only** at the `final` slot; when the
  final has any such candidate they are used to the exclusion of the interior menu, so the close
  lands stronger than every interior joint. When several are available the seeded variant picks
  among them (the final varies across seeds).
- `requires_major` — bool, default `false`. Filtered out in a minor key (a pure descent voices
  no raised leading tone, so minor keeps the turn finale, #0045).

`realise()` keeps the candidates whose gates pass **and** whose template defines the piece's
metre, then picks by the seeded variant. A `force_template` argument lets a composition_model
pin its final gesture, but only among this type's otherwise-legal candidates.

**Load-time cross-validation** (`_cross_validate`): every type a placed slot can emit must be in
`CADENCE_TYPES` and have a realisation menu; the **last** candidate of every menu must be the
ungated default (no `requires_tell`, `min_strength` 1, not `requires_final`, not `requires_major`)
so the list is never empty in either mode; every `requires_tell` must name a defined tell.

## `templates.yaml`

One entry per clausula, keyed by **schema name** then by **metre**. The structural
soprano+bass line of one cadence formula for one metre; `load_cadence_template` validates it
defensively and the renderer stamps it into Notes.

- `<schema>` — top-level key, the template name a realisation candidate references.
  - `"<num>/<den>"` — metre key (string, e.g. `"3/4"`, `"4/4"`, `"6/8"`). Not every template
    defines every metre; `realise()` only offers a candidate whose template covers the piece's
    metre.
    - `bars` — int `>= 1`. The clausula's length; a template whose span exceeds the half-bar
      grid (e.g. `cadenza_grande`, 3 bars) gets its own grid branch downstream.
    - `soprano` / `bass` — each a voice line:
      - `degrees` — list of scale degrees `1..7` in the local key (validated in range).
      - `durations` — list of fraction strings (e.g. `"1/4"`, `"3/4"`). Must be the same length
        as `degrees`, each value in `VALID_DURATIONS` or `CADENCE_BROADENING_DURATIONS` (the
        cadential full-bar broadenings), and **sum to `bar_length(metre) * bars`**.

Degrees are the local-key scale degrees; the renderer voices octaves and enharmonic spelling.
The final templates land the tonic full-bar on the resolution-bar downbeat — the property that
makes the final outweigh every interior joint.

**Which templates the policy draws.** The `realisation` menus reference seven: `cadenza_finale`,
`cadenza_piana`, `cadenza_grande` (the three final closes), `cadenza_doppia`, `cadenza_composta`,
`half_cadence`, `phrygian_cadence`. `cadenza_composta`/`half_cadence`/`phrygian_cadence` are also
the direct `CADENCE_TEMPLATE_FOR_TYPE` stamps in `constants_cadence.py`. The remaining entries —
`cadenza_semplice`, `comma`, `cadenza_trillata` — are defined here but **not** referenced by the
live policy menus (`cadenza_trillata` retains constant-level flags in `TRILL_WRITTEN_OUT_TEMPLATES`
and a comment in `harmonic_planner_dominant.py`; `cadenza_semplice` survives only in a test
builder default; `comma` has no source consumer). Treat them as reference/legacy shapes: adding
one to a menu is a deliberate act, and the last-candidate-ungated invariant still applies.
