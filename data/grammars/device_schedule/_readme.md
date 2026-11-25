# device_schedule

**The live, promoted grammars the device-schedule Forms compose from** — the running-figure
preludes and the two-part inventions. **`inventions.yaml` became live again on 2026-09-19**
(fingerprints W1): the invention, duetto and sinfonia declare `device_grammar: inventions`, and
their DEVELOPMENT walks it -- the walk cuts the span into a ground block and its panels, and the
ground's trade cells draw their links from the same slice's `entry_spacing.yaml`. That is a
different key from `schedule_type:` (which no genre still points at this slice, since `ca21c0b0`
deleted `invention_schedule.yaml` and `invention.yaml` composes `form: imitative`) and a
different Form: the device-schedule Form tiles a whole prelude from the walk, the imitative Form
walks only its development. `legality.yaml` still admits `invention x device_schedule`,
`tests/device_schedule_figure_overlay_test.py` reads it, and `vm_migration.md` 1.2 names it the
route back to the VM. These are the same artefacts the analysis pipeline mines
under `data/mined/<slice>/`, copied here by a separate, deliberate promotion; composition reads
*only* this folder. Five kinds of file live here, two of them per-slice, two shared and one per
genre texture:

| Kind | Files | Loader |
|---|---|---|
| Per-slice **schedule grammar** | `inventions.yaml`, `motion_preludes.yaml`, `preludes.yaml` | `device_schedule/device_schedule_grammar_load.py::load_schedule_grammar` |
| Shared **ISA / base recipes** | `base_recipes.yaml` | `device_schedule/device_schedule_grammar_recipes.py::load_recipes` (+ `device_schedule_recipe_device_parse.py`) |
| Shared **mined figure overlay** | `figure_recipes.yaml` | `realizer/realize_recipe_load.py::load_recipes` (merged with base) |
| Per-slice **cell vocabulary** | `preludes_cells.yaml`, `motion_preludes_cells.yaml` | `composition_model/device_schedule_cells.py::_load_vocab` |
| Per-genre **texture preset** | `textures/runner_companions_2v.yaml`, `textures/leaping_bass_2v.yaml`, `textures/arch_2v.yaml` | `planner/texture_preset_load.py::load_texture_preset` |

The organising principle throughout: **the slice is the category** (operator ruling 2026-08-02).
One grammar per slice, named after it and corpus-stamped; the five-bucket type classifier this
replaced collided filenames across genres and is gone. Where a slice states its own mined numbers
(`span_bars`, `figures:`) they **override** the shared authored/other-slice defaults per key, so a
mine of fifteen inventions cannot re-size five prelude genres.

---

## Per-slice schedule grammar (`<slice>.yaml`)

A mined device schedule for one slice. `parse_schedule_grammar` requires `meta` + `schedule`;
the only legal top-level keys are `{meta, schedule, members, figures}` — an unknown key is a hard
error (a misspelled `figures:` would silently serve another slice's overlay). All weights are raw
integer **counts** (never tidied to 100); the walk normalises each row at sample time.

### `meta`
Documentary except `type`. `meta.type` (str, **required**) is the schedule's name; `slice`,
`genre`, `n_pieces`, `modes`, and the `corpus` stamp (schema / db_label / derivations) record
provenance and are not read by `grammar_load`.

### `schedule` — requires `R` + `start` + `transitions`
- `R` — float in `[0, 1)`, the length knob (repeatability); `R = 1` never terminates and is
  rejected. Operator-tuneable.
- `start` — non-empty map `device -> positive-int count`, the first-device distribution. Every key
  must be a known device (below); `START` is never a value.
- `transitions` — non-empty map `predecessor_device -> {successor: positive-int count}`. Each
  predecessor must be a known device; each successor must be a known device **or** the terminal
  `END`.
- `span_bars` — **optional** map `device -> positive-int bars`: this slice's own mined device
  run-lengths (`analysis/device/extract_span_bars.py`). Present, it overrides `base_recipes.yaml`
  per device for this slice only (`ScheduleGrammar.bars_of` falls back to the base span for any
  device not listed). Absent or partial, the base recipe stands. Every named device must be known.

The eight known devices (`grammar_load.DEVICES`): `D.imitate`, `D.trade`, `D.sequence.down`,
`D.sequence.up`, `D.pedal`, `D.modulate`, `D.solo`, `D.close`.

### `members`
List of one entry per source movement, for the lambda fidelity dial (`lambda=0` rebuilds a
member's degenerate schedule; `lambda=1` = the aggregate). Each entry requires
`piece_id` (int), `mode` (str), `bars` (int), `path` (list of known devices). `piece_id` values
are corpus-generation-scoped `tMovement` ids, not BWV numbers.

### `figures` (optional overlay)
Whitelisted by `grammar_load` but **read by the realizer**, not by it: when present it is this
slice's own mined figure-realisation overlay and supplies the whole overlay, replacing the shared
`figure_recipes.yaml` for this slice. `inventions.yaml` and `motion_preludes.yaml` state their own; `preludes.yaml` does not
and reads the shared file (corrected 2026-09-15: `motion_preludes.yaml` has stated its own since
`241ad16d`). Schema is identical to `figure_recipes.yaml` below.

---

## `base_recipes.yaml` — the shared device-schedule ISA

Loaded once by the executor (not per slice). The figure / device / rule **vocabulary** every
device-schedule genre shares. `parse_recipes` requires the three spans `figures` + `devices` +
`rules`, each a non-empty map. The authored figure SHAPE params here (`notes_per_run`, `contour`,
`direction`, `axis_interval`) are deliberately not mined — measured 10x apart in slice size two
repertoires returned the same numbers, so they are a property of the realise primitive (#0293).

### `figures:` — `name -> {realize, ...shape}`
- `realize` — **required**, the realisation primitive; must be in `figure_isa.PRIMITIVES`
  (`state_subject`, `broken_chord`, `scale`, `hold`, `suspend`, `oscillate`). Only `realize` is
  validated by `_figure`; the shape params are consumed later by `realize_recipe_load._shape`:
- `notes_per_run` — `[min, max]` ints, the run length (absent = `[0, 0]`, legitimate for
  primitives that never reach a run resolver).
- `contour` — `{arch/up/down: weight}` distribution (arpeggio).
- `direction` — `{down/up: weight}` distribution (scale).
- `axis_interval` — `{semitones: weight}` distribution (oscillate/trill).

### `devices:` — `name -> {policy, harmony, span_bars, ...}` (`recipe_device_parse.parse_device`)
- `policy` — **required**, one of `device_isa.POLICIES` (`spin`, `pedal`, `cadence`).
- `span_bars` — **required** positive int, the device's characteristic length (the shared authored
  fallback a slice's mined `span_bars` overrides).
- `harmony` — **required** map carrying `op` (in `device_isa.HARMONY_OPS`); optional `dir`, `step`,
  `degree`, `strength`, `locus` ride along untyped-checked into the `HarmonyOp`.
- `develop` — one of `device_isa.DEVELOP_MODES` (`state` rotates in place, `descend`/`ascend` = a
  rosalia a step lower/higher). Default `state`.
- `expands` — non-empty map `figure -> positive-int weight`; every figure must be a known figure
  (the draw distribution the policy uses).
- `swap_period_bars` — optional positive int, the carrier-swap period (D.trade).
- `swap_halves_at` — optional float strictly in `(0, 1)`, the fraction of the piece where the swap
  period halves (the escalation). Requires `swap_period_bars` to be set, else it is a hard error.
  With `swap_period_bars` it is the N=2 `period_pair` clock's ONE home: a texture preset's
  `population: {reference: device_vocabulary}` points here and restates neither (RQ2, below).
- `bass_figure` — optional; a known figure name for the lower voice (D.pedal's `F.hold`).
- (`corpus_wide_cells.yaml` beside the `<slice>_cells.yaml` pools is the RETIRED corpus-wide
  prelude pool of 2026-08-19, read by no genre since the prelude break plan's A1 promoted
  `motion_preludes_cells.yaml` from the preludes slice's own vocabulary, 2026-09-16.)
- `figure_family` — optional; a spin texture in `_SPIN_TEXTURES` (`spun_dialogue`, `spun_parallel`,
  `spun_gesture`, `spun_suspension`, `spun_leapbass`). A non-spun family is rejected. Absent = the
  default texture. A genre's `contract: fixed_leaping_bass` overrides every spin device's family to
  `spun_leapbass` and switches its carrier swap off (`device_schedule_contract.py`) -- the same
  `period_pair` tenure law, with the contract zeroing the swap (`leaping_bass_2v`, below). The
  leaping bass's rhythm is no grammar field: it is BWV 850's every-beat strike on every praeludium. The
  parts core's M1w built a per-piece draw from a hull of Bach keyboard-prelude basses
  (`data/mined/_corpus/leapbass_bar_rhythm.yaml`, `planner.leapbass_rhythm`), NOT enabled: Bob refused it.

### `rules:` — `name -> {enforce, scope}`
- `enforce` — **required**, a checker in `device_rules.CHECKERS`
  (`metric_consonance`, `role_braid`, `no_parallels`, `raise_final_third`).
- `scope` — `global` (default), or a **single-key** map `{phase: X}` or `{device: X}`. Any other
  kind is rejected.

---

## `figure_recipes.yaml` — the shared mined figure overlay

The **fallback** figure-realisation overlay (not the authority): one slice's measurement (the
`preludes` workset, stamped in `meta.slice`/`genre`), read by any prelude slice that does not
state its own `figures:`. `realize_recipe_load.load_recipes` merges it with `base_recipes.yaml` —
SHAPE + `realize` come from base, the mined distributions and counts come from here, and `realize`
must agree wherever both declare it. Currency-only (#0293): it ships the `currency` distribution
alone, the one field that separates repertoires. Requires a non-empty `figures:` span.

### Each figure entry
- `realize` — the primitive (must agree with base where base declares it).
- `n` — provenance counts `{cells, pieces, runs, notes, maj, min}` -> `RecipeEvidence`.
- `currency` — `{denominator: weight}` distribution (the note-value mix, e.g. `{16: 47, 8: 41}`),
  canonicalised sorted at load. Absent -> `None` (the figure keeps its authored shape, no drop).
- `evidence.chordtone_pct` — int, folded into the evidence.
- `evidence.currency_censored` — `{denominator: weight}`, the censored-duration distribution used
  where `currency` is absent (S4.2, #0293).
- `provenance: insufficient_n` — marks a figure the mine could not measure (e.g. `F.subject`); it
  keeps the authored base shape.

---

## Per-slice cell vocabulary (`<slice>_cells.yaml`)

The invariant-cell pool a `cell_source: mined` genre draws its figure from (`device_schedule_cells.py`;
the prelude path — an invention keeps the subject generator). Mined by
`analysis/device/extract_cell_vocab.py`, promoted per slice — **except `motion_preludes_cells.yaml`**,
which is built CORPUS-WIDE from the whole `canonical.db` by `tools/corpus/build_prelude_cells.py`
(every movement's invariant cell, filtered to prelude-suitable running figures via
`is_prelude_suitable`), so its pool is not the motion-prelude slice's four cells but ~26 figures
drawn from across the corpus (operator ruling 2026-08-19: four cells made two seeds draw the same
figure). `_load_vocab` requires a mapping with a **non-empty `cells:` list**.

### Each `cells[]` entry — keys the loader reads
- `intervals` — list of ints, the cell's diatonic contour (consecutive step sizes).
- `durations` — list of duration strings (`Fraction`, e.g. `1/16`, `3/16`). Length must equal
  `len(intervals) + 1` — one duration per note. Together these two build the `GestureCell`.

### `source.metre` is LOAD-BEARING (#0507, 2026-09-21)
Every entry's `source.metre` is now READ, by the metre gate and by the metre palette. A row without
one is a corrupt pool and the loader throws naming the re-mine; it is no longer documentary. It was
recorded from the first mine and consumed by nothing, which is exactly how a 3/8 figure came to tile
a 3/4 bar twice and regroup it 6+6.

### Documentary-only keys (parsed by nothing)
- `meta` — `slice`, `genre`, the `corpus` stamp, and `excluded` (the tiling-floor exclusion ledger,
  e.g. through-composed movements that contributed no cell).
- The rest of each entry's `source` (catalog_number / ordinal / title / mode) and `evidence`
  (`bars`, `coverage`, `anchor_degrees` seat evidence — recorded, not yet consumed; `GestureCell`
  carries intervals + durations only).

At draw the pool is seeded-shuffled then ranked (variety-first, or contour-first when a Form like
`prelude_arch` asks for an `arpeggio`) and filtered by three gates: `device_schedule_cell_metre.
cell_fits_metre` (the statement must divide the composing bar AND its repeat must fit that bar's
beats — the 2026-09-21 ruling), `_interesting` (`no_repeat`), and the caller's seat probe. An empty
draw throws, naming each gate's toll.

---

## Texture presets (`textures/<name>.yaml`)

A spun-path genre's TEXTURE at one voice count (`prelude_voices.md` S4.3), named by its `texture:` key
and authored, not promoted from `data/mined/`. It states the `voice_count` and `contract` it is for
(the resolver refuses a genre that disagrees), a `clock` -- the tenure law that deals the body's bars
to owners, and that law's population -- the device table and the holder weights. **At N=2 every value
already has a home the engine reads, so a preset REFERENCES the home and restates no number** (RQ2,
ruled 2026-09-23; L017): the population `device_vocabulary` is the D.trade row above and
`phase_bank` the arch's `SPIN_SWAP_BARS`; the device table `base_recipes` is each recipe's
`figure_family` and `phase_bank` the arch's authored families. S2's N=3 presets list measured `rows:`
instead, held to the hull floor unless a `floor_exception` is ruled. A preset also names who leads, by
owner selector (`owners`), whether it closes on the held-foundation gather (`pre_cadence_gather`), how
its running figure enters each bar (`figure_entry`: `rotation`, or `voice_led` on `leaping_bass_2v`,
`praeludium_figure_entry.md`), how fill 1 carries its statements (`figure_carry`: `line` on the prelude and the
praeludium, `rotation` on the arch -- CHORALE was refused there and deleted when M1p closed, `figure_memory.md` S3.0, S3.6), which hand-off marks its plan may stamp (`handoffs`: `palette: [echo]` with `modes: {echo: report}` on all
three -- a policy PER MARK since KB3.3, a `hard` `yield` reserved to the new formations -- `figure_memory.md` S5, the parts core's M1), and its SEAT TARGETS (`seat_targets`: a file in `data/seat_targets/`, where each part's chord root is seated
-- 64 / 52 and the principal lift 12 for all three, `ear_approved_2v`; `nvoice_parts.md` §3.3, the parts
core's K4). An OPTIONAL `co_run_causes` (A3b) lists the owner causes whose turn runs two parts at once --
`[swell]` on `runner_companions_2v`, absent (none) on the other two. An OPTIONAL `figure_rhythm` names a file in
`figure_rhythms/`, the running figure's sectional rhythm (`planner.figure_rhythm_sections`): `sectional` on
`leaping_bass_2v`, absent (none) on the other two. Keys are exact, `schema` is
`texture_preset` and `name` is the file stem; the grammar is `grammar.md` §
*data/grammars/device_schedule/textures/\*.yaml*, the values `definitions.md` § *Texture Presets*.
Read today: `clock.law` (the resolver and each Form's `assert_tenure_law`), `owners` (the owner
planner), `pre_cadence_gather` (the device walk's gather), `figure_entry` and `figure_carry` (fill 1 of the line plan,
`planner.spun_runner_carry`, on both spun Forms), `handoffs` (the marks' palette and modes, `planner.texture_preset_handoffs`; the echo stamp `planner.echo_stamp`) and
`seat_targets` (the figure register trajectory and the texture plan); `clock.population`, `devices` and `holders` are validated and read by
nothing yet -- the N=2 laws read their homes directly, and the span texture plan (S1.0 C5) reads the
device table.
