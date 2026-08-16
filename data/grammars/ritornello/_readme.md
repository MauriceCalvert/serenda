# ritornello

**The four-layer deep-grammar stack for the ritornello Form** (the BWV 1054 genre). Together the
files describe one concerto-ritornello movement top-down: a *program* of segments, each segment's
*harmonic skeleton*, each recipe's *bar-by-bar figure script*, and the shared *cell vocabulary*
those figures draw contours from. The consumers live under `src/grammar/` (the figure modules that
bind the cell tables are in `src/grammar/figures/ritornello/`). Every file is authored-as-data
(A003) and parsed defensively — faulty YAML throws at load naming the file, the entry, and the fix.
The real loader is named per file below.

## The stack, top to bottom

| File | Layer | Loader (`src/grammar/`) |
|---|---|---|
| `program.yaml` | segment program + length ranges | `program_loader.py::load_program` |
| `skeletons.yaml` | harmonic skeleton per recipe | `skeleton_lang.py::load_skeletons` |
| `bar_programs.yaml` | figure script per recipe | `bar_interpreter.py::load_bar_programs` |
| `cells.yaml` | figure contour vocabulary | `tables.py::parse_cells` |

The layers are cross-validated at load: `load_program` checks that every program entry's `kind`
resolves — for every reachable `$field` substitution — to a skeleton recipe (`skeletons.yaml`)
**and** a bar program (`bar_programs.yaml`) of the same kind. Segment bar counts derive from the
composed skeleton's span sum; there is no hand-written length arithmetic. Keys resolve through
`grammar/key_resolver.py::key_symbols`.

---

## `program.yaml` — the form program

Requires the four keys `{ranges, odd_delta, rung_step, ladders}`, plus **exactly one** of the
part-naming forms: `a_segments` + `b_segments` (the two-part ritornello, kept verbatim) or a
`parts:` list of `{name, segments}` (the general N-part form). `performance` is optional under
either. Any other top-level key is rejected.

- `ranges` — non-empty list of `[field, lo, hi]` (ints, `lo <= hi`, field names unique). The
  stretchable-length table. **List order is load-bearing**: it is both the seed-draw order and the
  adjustment-walk order, so reordering changes every seed's piece.
- `odd_delta` — list of field names (each must appear in `ranges`) that move the piece total by 1
  per step (B-part, un-doubled); every other field moves it by 2.
- `rung_step` — mapping with exactly `{field, choices}`; `choices` a non-empty int list (the B3
  head-quote ladder rung steps, e.g. `-1` down a 2nd, `-4` down a 5th).
- `ladders` — mapping whose keys are **exactly** the `rung_step.choices`, each a non-empty list of
  key symbols; all ladders must have the same rung count. The key path per rung step.
- `a_segments` / `b_segments` (or `parts[].segments`) — non-empty ordered lists of segment
  **entries** (below).
- `performance` — optional list of part names (each must be a declared part) that a repeat sounds
  twice (A004).

### Each segment entry
A mapping whose keys are a subset of `{kind, recipe, key, foreach, recipes, params}`.
- `kind` — **required**, the segment kind (`R1`, `E1`, `B3`, …); it is what the cross-validation
  resolves against skeletons and bar programs.
- A **plain** entry needs `recipe` (a skeleton/bar-program recipe name, which may carry one
  `$field` substitution, e.g. `r1_c$r1_cascade`) and `key` (a key symbol).
- A **foreach** entry sets `foreach: rungs` (the only supported value) and `recipes` mapping
  exactly `{launch, major, minor}` to recipe names — the B3 rung triple. It may not carry
  `recipe`/`key`.
- `params` — optional mapping binding `SegmentParams` fields to `$field` draws or literals (e.g.
  `{plateau_bars: $e2_plateau}`).

---

## `skeletons.yaml` — harmonic skeletons

Top level holds `{fragments, recipes}` and may hold `bar_length`; nothing else.

- `bar_length` — optional whole-notes-per-bar as a **span string** (`"1"` = 4/4 default, `"3/4"`,
  `"3/8"`). A number is refused (float imprecision); absent defaults to `1` (4/4). Every fragment
  must fill whole bars at this length.
- `fragments` — non-empty mapping `name -> [chord_row, ...]`. Each **chord row** is
  `[degree, quality, span]` with an optional trailing `"raised"`:
  - `degree` — int in `[1, 7]`, the 1-based natural-scale root in the segment's own local key.
  - `quality` — in `plan_types.CHORD_QUALITIES` (`maj`, `min`, `dom7`, `dim7` — absolute interval
    stacks; sharp-side chromatics ride the quality, `grid_builder` raises naturals).
  - `span` — whole-note fraction string matching `^[1-9]\d*(/[1-9]\d*)?$` (`"1"`, `"1/2"`,
    `"3/4"`, `"1/8"`).
  - trailing `"raised"` — marks a raised root (dim7 leading-tone use).
  A fragment's spans must sum to a whole number of bars.
- `recipes` — non-empty mapping `name -> {kind, parts}` (exactly those two keys). `parts` is a
  non-empty list; each **part** is either a fragment name (repeat 1) or `{part, repeat}` where
  `repeat` is a positive int or a `$`-prefixed `SegmentParams` field. Every fragment named must
  exist. Variants are separate named recipes (`r1_c1`/`r1_c2`, `b5_open`/`b5_close`, the b3 rung
  trio) selected by the planner, not switches.

---

## `bar_programs.yaml` — per-recipe figure scripts

Top level is a non-empty mapping `recipe_name -> [step, ...]`, one program per skeleton recipe,
mirroring it bar for bar (the interpreter asserts the bar cursor lands exactly on the segment's
bar count).

- Each **step** is either a bare figure name (no args) or a one-key `{figure: {arg: value}}`
  mapping. `figure` must be in `registry.known_figures()`.
- Arg **values** are literals (`int`/`bool`), or a string reference: `$<field>` (a `SegmentParams`
  field) or `$index` (the 0-based iteration of a step carrying `repeat`).
- `repeat` (an arg) — a positive int, or a `$`-prefixed `SegmentParams` field; it cannot be
  `$index`. A step using `$index` must carry a `repeat` to iterate.

Figures such as `spin`/`turn`/`dialogue`/`lift` take a `variant_offset` added to the segment's
drawn cell variant.

---

## `cells.yaml` — the figure contour vocabulary

The A003 data half of the figure modules (`figures_tutti`, `figures_solo`, `figures_b`,
`figures_chain`/`figures_walkup`, `render_epilog`, `render_far`, `suspension`). Parsed by
`tables.py::parse_cells`, which requires the file to define **exactly** its known table set — a
missing or extra table is rejected. Offsets are diatonic steps unless a table's semantics say
otherwise; the figure modules bind their constants via `cell_row(name)` / `cell_rows(name)`.

Two arities of table, each validated against the consuming figure's fixed contract:

- **Flat single-row tables** (`_ROW_ARITY`) — one flat integer list of the stated length:
  `turn_bass`(8), `scaffold`(8), `axis_cell`(8), `axis_cell_2`(8), `z_descents`(4), `tail_run`(4),
  `y_bass`(8), `y_pickup`(3), `p_ascent`(8), `lament_cell`(16), `relaunch`(4),
  `suspension_timing`(3), `cadence_suspension`(3).
- **List-of-rows tables** (`_ROWS_ARITY`) — a non-empty list of equal-arity integer rows:
  `turn_variants`(16), `spin_shapes`(8), `chain_cells`(8), `pad_walks`(4), `k_climbs`(4),
  `y_cells`(3), `returning_cells`(4), `bariolage_masks`(4).

Special validation (`_check_special`):
- `y_cells` rows are `[slot16, offset, dur16ths]`: `slot16` in `[0, 15]`, `dur16ths >= 1`.
- `bariolage_masks` are 0/1 register selectors (0 = pedal, 1 = upper octave).
- `suspension_timing` / `cadence_suspension` are `[prep_slot16, hold16, resolve_dur16]`; `hold16`
  must be `>= 2` sixteenths (a shorter hold cannot cross the accent — it would be an appoggiatura,
  not a suspension; finding #0145).
