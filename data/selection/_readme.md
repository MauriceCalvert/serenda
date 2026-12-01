# `data/selection/` — which corpus movements a measurement reads, and by what criteria

These files fix the evidence a measurement reads. One describes which movements qualify. The other describes the families and thresholds used to recognise their roles and textures. This makes a selection reproducible before a reader gets to the notes.

They exist because those answers used to be python literals in `tools/research/nvoice_corpus.py` — eleven
`Population(...)` objects, ~60 module-level thresholds, and a hand-written derivation script whose
per-population filters were lambdas. A population, a voice count or a threshold could only be added
by editing code, and the module staged its own constants back out under their PYTHON names, so the
artefact was a transcription of the code rather than a record of the data. Now the code reads these
files and echoes them.

| File | Holds | Loader |
|---|---|---|
| `families.yaml` | the bar-role thresholds, the three selection FAMILIES and their gates, and the named SELECTIONS | `tools/research/nvoice_selection_load.py` → `load_criteria()` |
| `populations.yaml` | the named number sets, movement sets, duplicate sources and bases, and the pinned POPULATIONS with the recipe that re-derives each | `tools/research/nvoice_population_load.py` → `load_populations()` |
| `mined_scope.yaml` | the STRICT scope of each formation class a value is MINED from: its one composer and the works excluded (doubtful, arranged), each with its reason (nvoice_parts.md "How to read"; stage O) | `tools/research/promote_part_homes.py` → `load_scope()` |

(The parts census's `formations.yaml` and reviewed `part_map.yaml` live here too: `tools/research/nvoice_formation_load.py`
and `tools/research/nvoice_part_map_load.py`, documented in `docs/Tier4_Specs/nvoice_parts_census.md`.)

`tools/research/nvoice_population_load.load_selection_data()` loads both, each checked against the other, and
`tools/research/nvoice_corpus.py` — the module every S0 N-voice tool imports — loads it once at import.

## The data / code line

**Data, here:** a measured or ruled value; a set of movements; a set of catalogue numbers; a corpus
label; the reason a source is refused; which selection a population takes; how many voices it has.

**Code, in `tools/`:** arithmetic identities (twelve semitones to an octave, four quarters to a
whole), float tolerances, the five bar-role tokens `R R' C H T` (every reader switches on them, so a
YAML re-spelling could only drift), the three selection TESTS (`accepted`, `figural`, `one_runner` —
each is an algorithm), and the NAMES of the gates and recipe verbs (a gate no reader applies would be
a silent no-op, so the reader's own list is what the loader validates against).

A new population, a new selection, a new voice count or a moved threshold is an edit **here**. A new
KIND of test, or a new gate, needs code — and that is the honest boundary.

## `families.yaml` (schema `nvoice_selection_families/1`)

- `roles:` — eight thresholds that decide a voice's role in a bar. One reading at every N and in both
  families: `r1_coverage_min`, `runner_ioi_max` (the ruled runner note value), the two onset-runner
  shares, `held_coverage_min`, `held_slots_per_onset`, `currency_ioi_max`, `min_gate`.
- `families:` — `streams` (one actuator is one voice; N=2 and N=3), `lines` (distinct lines after an
  organ-registration doubling merge; N=4 today) and `actuators` (figure memory M1.0: the movement read
  raw, every actuator carrying a non-junk note, at one of the population's LISTED actuator counts, with
  no gates -- `tools/research/nvoice_select_actuators.py`; a metre change or a double stop is the reading tool's
  refusal, counted there, never this family's). Each declares:
  - `candidacy:` — `matching_live_count` or `whole_scope`. **This is the one asymmetry between the two
    families that used to be invisible**: STREAMS reads a movement AT a voice count, so one with
    another live count is no candidate at this N; LINES censuses the whole scope and records the line
    count as a refusal. It shows in every reject list, so it is declared.
  - `reject_duplicate_sources:` / `reject_number_sets:` — sources refused before any texture is read.
  - `gates:` — the family's own thresholds, by the name its reader applies them under.
- `selections:` — `accepted`, `r1_figural`, `rev2_figural`, `trusted`, `fig_solo`, `every_actuator`.
  Each names its `family`, its `test`, and that test's own data.

`streams` and `lines` answer several of the same questions with **different numbers and different units** —
`streams` chord share .10 against `lines` .05; `streams` liveness a .05 share against `lines` 8 notes
or a .03 share; `streams` crossing per adjacent PAIR against `lines` crossing per onset SLICE. Each is
the criterion its own populations were measured under, so reconciling them would move measured values.
They are stated side by side, never merged.

## `populations.yaml` (schema `nvoice_populations/1`)

- `number_sets:` — catalogue NUMBERS (every ordinal of those works). `motion_preludes` reads its
  numbers off that committed slice's own provenance query rather than restating them. A set a family
  REFUSES states its `reject_reason`, the words that stand against the movement in the reject list.
- `movement_sets:` — a named set of movements with the reason it is named; a recipe drops one
  (`without:`) or adds one (`plus:`).
- `duplicate_sources:` — one piece of music encoded twice in the catalogue.
- `bases:` — where a derivation starts. `genre_slice` resolves through `analysis.io.selection` against
  the live corpus; `lines_scope` is the relaxed keyboard/organ census scope. A base that is ALSO a
  committed mined slice names it as `staged_slice:`, and the re-derivation then reports what the live
  corpus offers that the staged folder never held.
- `populations:` — `voices`, `family`, `selection`, `bar_measure`, `design_bars`, `cite`, the pinned
  `members`, an optional `gate_overrides`, and `derive:`. `voices` is ONE count, except on an
  `actuators` population, where it may be a LIST of counts (`m1_pilot` and `m1_carry` list [2, 3, 4]:
  narrowing either would change what it is). A list never derives from a `base:`, which is read at one
  count; the loaded `Population` holds `voice_counts`, and its `voices` refuses a multi-count population
  by name, so a single-count reader never takes one of several.

### `derive:` — the recipe

Exactly one of `base:`, `from:` (a parent population declared **earlier** in the file, or the literal
`members`) or `union:` (several parents). Then, in order:

| verb | meaning |
|---|---|
| `candidates:` | a selection that narrows the base BEFORE the reject list is taken |
| `plus:` | a movement set added to a `union:` |
| `keep:` | the selection the chosen members pass |
| `numbers_in:` / `numbers_not_in:` | a number set the member's catalogue number must be in / out of |
| `without:` | a movement set dropped |

`candidates:` exists because a reject list should be about its own question: `lute`'s rejects are the
figural non-lute movements, not every two-voice prelude in the slice.

**Order is load-bearing.** A parent is derived before its children, so it is written before them; the
loader refuses a `from:` that names a population declared later, which also makes a cycle impossible.

## Addressing, and why

A movement is `[catalog, number, ordinal]`, never a movement id. `canonical.db` was rebuilt for the
cello split (#0461) and every id above about 375 moved (#0484), so an id pins different music after
the next build. The triples are resolved against the corpus in front of them, at read time.

## Regenerating and checking

`members:` is the pinned list the design measured; `derive:` is how it is reproduced. Re-run the
re-derivation from the **main checkout** (the corpus DBs are gitignored and live only there):

```
.venv\Scripts\python.exe tools\research\nvoice_corpus.py --db D:\projects\serenda\corpus\canonical.db
```

It prints one line per population and exits non-zero if any fails to reproduce, and it stages the
proof under `data/mined/nvoice/populations/populations.yaml` — a **different file with the same
name**: that one is the staged RESULT (`derived_bars`, `reproduces`, `not_selected` with each reject's
reasons, the bar-clock census, and these two files echoed under `criteria`). This folder is the
authored pin; that one is what the corpus said about it.

A member that no longer passes its family's selection is a **hard stop**, not a silent drop: the
re-derivation throws and names the movement and the reasons.
