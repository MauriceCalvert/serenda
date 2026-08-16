# figuration

**The diminution-figure vocabulary — the stock ornamental shapes that fill the gap between two
structural anchors.** The live consumer is `episode/figure_select_tables.py`: its two cached
loaders populate the per-interval melodic table and the bass table from this folder on first
call and persist them (`_melodic_cache` / `_bass_cache`), and `DEFAULT_FIGURE_SOURCE` serves
them to the gap-fill / tiling / anti-planing selector in `episode/figure_select.py`. A figure is
a sequence of relative diatonic **degree offsets** starting at `0`; its span (`degrees[-1]`) is
the interval it bridges, and the table is keyed by that span.

The figures were catalogued after Quantz (*Versuch*, 1752) and CPE Bach (*Versuch*, 1753); the
now-superseded gap-based design that shipped them is written up in `figuration.md` (retained as
historical reference — its "cadential.yaml" and "rhythm_templates.yaml" files do not exist).

## What is actually loaded

Only two inputs feed the live loader:

- **`diminutions/*.yaml`** — the per-interval melodic table (one file per interval-transition).
- **`bass_diminutions.yaml`** — the accompanying-bass table.

`diminutions.yaml` (the 31 KB monolith at the folder root) is the **legacy single-file form** of
the same melodic vocabulary, interval-indexed by top-level key. `load_melodic_figures` reads the
`diminutions/` subfolder, not this file — it is retained reference, not a live input.

Because the loader only reads the fields listed below, many keys the YAML carries from the
superseded design (`contour`, `polarity`, `arrival`, `placement`, `character`,
`harmonic_tension`, `requires_compensation`, `compensation_direction`, `is_compound`,
`chainable`) are **documentary only** — parsed by no live code. They are described here as
vocabulary, but changing them changes nothing in composition.

## The melodic table (`diminutions/<interval>.yaml`)

One file per interval-transition, sixteen in all: `unison`, `step_up`/`step_down`,
`third_up`/`third_down`, `fourth_up`/`fourth_down`, `fifth_up`/`fifth_down`,
`sixth_up`/`sixth_down`, `seventh_up`/`seventh_down`, `octave_up`/`octave_down`. All share one
schema. `load_melodic_figures` globs the folder, sorted; an empty folder is a hard error.

### File-level keys

- `delta` — **int, required.** The interval every figure in the file spans, in diatonic steps
  (`0` unison, `+1` step up, `-3` third down, `+7` octave up, …). The loader asserts each
  figure's own `degrees[-1]` equals this `delta`; a mismatch names the offending figure.
- `entries` — **required, non-empty list** of figure mappings.

### Each `entries[]` figure — keys the loader reads

- `name` — str, the figure's identifier (used in assertion messages).
- `degrees` — list of ints, the relative diatonic offsets. `degrees[0]` must be `0` and there
  must be `>= 2` positions (`Figure.__post_init__`); the last equals `delta`. Length must not
  exceed `FIGURE_MAX_LEN` (`8`, `constants_humanisation.py`) — the gap-tiling trigger keys off
  it, so the assertion names the constant to raise.
- `weight` — float, the selection probability (historical frequency). Read into `Figure.weight`;
  the selector sorts candidates by it.
- `cadential_safe` — bool, usable near a phrase ending.
- `minor_safe` — bool, survives melodic-minor inflection. A minor key filters out
  `minor_safe: false` figures before selection.
- `requires_leading_tone` — bool, needs the raised 7 (filtered out where unavailable).
- `max_density` — str, one of `low` / `medium` / `high` (the rhythmic ceiling; `_DENSITY_RANK`).
- `repeatable` — bool, may sequence more than once. Default `true` in the `Figure` dataclass.

`degrees` also drive two derived properties the selector uses but that the YAML does not state:
`is_smooth` (every internal move a step or third) and `contour_signs` (the per-attack direction
signature, used to detect organum fusion, #0095).

## The bass table (`bass_diminutions.yaml`)

Continuous accompanying-bass patterns with **fixed durations** (not scaled to the gap, unlike
melodic figures). Top-level keys are span-name buckets (`step_up`, `third_down`, …); the loader
ignores the bucket name and re-keys each figure by its actual span (`degrees[-1]`).

### Each bass figure — keys the loader reads

- `name` — str, identifier.
- `degrees` — list of ints from `0`. A figure with fewer than 2 positions (a single-note
  sustain) is **skipped** — it cannot shape a knot gap.
- `durations` — list of `"num/den"` strings (whole-note fractions: `"1/16"` = semiquaver,
  `"1/8"` quaver, `"1/4"` crotchet). Parsed to `Fraction`; length must equal `degrees`.
- `character` — str, one of `energetic` / `plain` / `sustained`, **required and validated**. The
  loader maps it to the figure's `max_density` (`energetic->high`, `plain->medium`,
  `sustained->low`); any other value is a hard error. All bass figures are loaded with
  `weight=1.0`, `cadential_safe=true`, `minor_safe=true`, `requires_leading_tone=false`.
- `direction` — str (`ascending` / `descending` / `static`). Documentary; not read by the loader.
- `motor` — bool, marks a continuous motor-rhythm pattern. Documentary; not read by the loader.
