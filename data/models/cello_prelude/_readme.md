# models / cello_prelude

**What composition reads here today: the SURFACE tables only.** R10 retired ruling R4 below
(`docs/Tier3_Design/cello_prelude_rules_layer.md` S12.1): no piece draws or follows a model. The
`weave` engine takes the metre and key itinerary from the promoted form rules
(`solo_line_synth.synthesized_plan`), the length and phases from a drawn form archetype
(`solo_line_rules_draw.drawn_form`), and the regions, pedals, apex, close and devices from
`solo_line_rules_plan`; from a model file it reads only `bass`, `top`, `clock`, `figure`, `weave`, the
final chord's intervals and `block_tile_end`, and only from the ONE file in the piece's own metre,
chosen, not drawn (`solo_line_rules_draw._surface`, rules layer S6.4) -- `bwv1007.yaml` for 4/4,
`bwv1009.yaml` for 3/4. So a minor piece is reachable (rules layer S12.6) and reads a major model's
surface tables. `solo_line_plan.drawn_model` / `model_plan`, the R4 draw below, are called only by
tests. The rest of this file describes the files as R4 made them.

**One file per Bach prelude, holding that prelude's ARCHITECTURE.** Under ruling **R4**
(`docs/Tier3_Design/cello_prelude.md` S6, retired by R10 as above) a cello-prelude composition drew ONE
model and followed it in a new key: its bar count, its phase order and proportions, its key itinerary,
its pedal runs, its climb and its close. What varies between two pieces on the same model is the key, the figure material
and the harmonic detail inside each phase — never the architecture, and the devices of two models
are never recombined. With n = 3 preludes and one instance of each device per prelude, there is no
evidence that a mixed architecture works.

These files are **promotions, not measurements** (ruling **R7**, build stage S0). Every value is
copied from `data/mined/cello_preludes/`, and **`tests/analysis/cello_prelude_model_test.py`
re-reads each cited path and fails if a value here disagrees with its mined source.** Do not hand-
edit a value to make something compose: fix the mine, re-run it, re-promote, re-run the test.

## What is here

| File | Prelude | Metre | Bars | Home | The architecture in one line |
|---|---|---|---|---|---|
| `bwv1007.yaml` | BWV 1007/1 | 4/4 | 42 | G major | opens over a tonic pedal, leaves at bar 5, home by 13, no chains, and ends with a five-bar dominant-pedal block that carries a chromatic climb to the apex and runs straight into one held chord |
| `bwv1009.yaml` | BWV 1009/1 | 3/4 | 88 | C major | opens with scales, leaves by sequence at bar 8, a long vi region, home by 29, chains over a third of the piece, a seventeen-bar dominant-pedal block at the exact half holding the apex, and a written-out closing tonic pedal with a trill |

**There is no `bwv1008.yaml`, deliberately (ruling R5).** BWV 1008 is the family's only minor
model and it has **no figure unit at all** — a free melodic line (figure-unit bar coverage 0.03
against 0.38 and 0.24), so a piece built on it would borrow its figure vocabulary from the two
major preludes on no evidence (S8.8). It waits until a major piece has passed the operator's ear.
Its arc and harmony are measured and stay in `data/mined/cello_preludes/`; only the promotion waits.

## The file contract

Each block states where its values come from, and the test enforces exactly these three forms.

- **`sources:`** — a map `field -> "<alias>#<dotted path>"`. The alias is a key of the file's own
  `mined:` map, so a model cannot cite a file it has not declared. A path segment is a mapping key,
  or a list index when the node is a list (`bars.0`). A field name may itself be dotted
  (`seams.n`), which addresses the field inside a nested mapping of the same block.
- **`derived:`** — a map `field -> rule`, computed from **other fields of the same file**, each of
  them itself sourced. The rules, all implemented in the test:

  | Rule | Reads | Gives |
  |---|---|---|
  | `bwv_number_of_part_key` | `identity.mined_part` | the BWV number |
  | `mode_word_of_key` | `identity.home_key` | `major` / `minor` |
  | `unit_name_from_bars_and_metre` | `figure.unit_bars`, `identity.metre` | `beat` / `half_bar` |
  | `tile_end_from_seam_landing` | the block's `seams` | which end of the tile the pedal occupies |
  | `arch_types_overlapping` (rows) | `arch.rows` | the coarse types a phase covers |
  | `apex_bar_inside_span` (rows) | `apex.bars` | whether a pedal run holds the apex |

- **`row_source:` + `row_fields:`** — a row list is element-for-element the mined list, each field
  read at its own path inside one mined element. `row_derived:` adds the row rules above.

Beyond the sources, the test asserts the structure the mined files cannot state on their own: the
phases, the coarse `arch` types and the key regions each **tile the piece exactly** (no overlap,
no gap, first bar 1, last bar the mined bar count); every `at` is that span's own fraction of the
piece; the dominant block's `run` addresses the pedal row it claims; the close ends on the last
bar. Its rejects are mutations of these real files: overlapping phases, a gap, a bar count that
disagrees with the mined movement, a drifted value, a dead path, a flipped derived field.

## Reading a model

- **`arch`** is the coarse shape — `opening`, `excursion`, `home_stretch`, `pedal_block`, `close`
  — as the hand-read chord grid segments it. **`phases`** is the finer list the form miner found,
  each row naming the coarse types it covers. Both tile the piece; read `arch` for proportion and
  `phases` for what happens.
- **`pedals`** holds every bass pedal run. `harmony: pedal` means the chord changes above it,
  `static` that it does not. `strike_bar`/`strike_slot` is the run's first strike — **the bass is
  re-struck, never held**. `dominant_block` is the one block the piece builds on its home dominant;
  `occupies_tile` says which end of the figure tile the pedal sits at, and the two models are the
  same device mirrored: 1007's D3 **ends** each tile (the seam leaps up away from it), 1009's G2
  **opens** each tile (the seam leaps down back onto it).
- **`climb`** carries `method` — the design's NAME for what the sourced evidence beneath it shows,
  stated in `cello_prelude.md` S2.4 and marked by `method_stated_in`. It is the one field in these
  files that is not itself a mined value.
- **`close`** is the last eight bars, bar by bar, in mined terms: `multistops` > 0 is a chord,
  a non-empty `silence` is a rest, `modal_ioi: 1/32` is the trill (1009 bar 86), `figure_class` is
  the bar's figure. `final_chord` gives the last sonority's spacing above the bass.
- **`chains`** is the hand-read chain coverage: chains of four or more chords moving the same way.
  1007 has none; they belong to the 1009 model. `chains.hand` lists them as rows (class, bars, chord
  count, each root at its `bar.beat` position in the model's own key, the bass class).
- **`sequences`** are the period-2 runs of the hand grid: a two-chord cell restated at a constant step,
  `classes` naming its two link classes in order. With the chains they are the model's HARMONIC DEVICES:
  the solo line's walk holds their link classes at these bars and draws their roots (cello_prelude.md
  S8.11), so a piece on this model keeps Bach's sequences without copying his roots.
- **`phase_degrees`** is the chord-time share of each degree in the model's own dominant-pedal block and
  close (hand roots). The walk keeps those two spans to the degrees listed, and reaches the arch's close
  by V -> I (S8.11).
- **`figure`** is the model's own figure vocabulary (cello_prelude.md S8.14). **The LINE no longer reads
  it** (ruling R8, 2026-09-18): a cell's shape is drawn from the FAMILY's pooled vocabulary in
  `data/grammars/cello_prelude/line_cells.yaml`, measured at the notated beat, because at the model's
  own tile size only one prelude has tiles at all and a 4/4 piece could draw nobody else's. The block
  stays here as the promotion it is, proved against the mine by this directory's test, and `cells.yaml`
  re-reads the same tiles per prelude at the family's grain. `tile_whole_notes` is the
  figure WINDOW — 1007's half bar, 1009's beat — and `note_value` the currency its onsets count in.
  `moves` counts how one tile moved to the next, by harmonic context (same root; root change over a held
  bass; root change with the bass moving) and by whether the pair crossed a bar line; the line draws its
  move from that cell. `templates.rows` is every tile of the piece as a line draws it: `onsets` in the
  currency from the tile's start, `offsets` each note as a diatonic step above the tile's chord root (the
  lowest 0-6 steps up), `alterations` the notes off the natural scale, `phase` the coarse arch type of its
  bar and `opens_bar` whether it began one. A row with no onsets is a SILENT tile, and every one of them
  in the three preludes sits in a bar whose first tile is a struck multi-stop chord held through it
  (S8.15); the line draws none until S6 writes the chords. `multi_stops` counts the onsets of the tile
  that were chords — the template records their TOP note only.
- **`bass`** is the model's own bass outside its pedals, the chains that hold their bass, its step runs and
  its close (census statistic 8): the member each FREE anchor takes against its chord. The anchor chain draws
  the free bars with these counts (S8.13); how a member is reached, the sizes, the band and the seats are the
  family's (`walk_bass.yaml`), because a falling step lands on an inversion and a root is reached by a leap.
  The chains' own bass class (`chains.hand` rows) fixes a ROOT chain's bass on its roots.

## What these files deliberately do NOT carry

Not invented, not promoted — each owed to a later stage or another file:

- **Chord quality and sevenths.** The M2 chord reader is 0.63 strict / 0.67 on roots
  (S0, S7), so no quality label is design-grade. The models carry no `chords_above`; the degree
  grammar belongs to `data/grammars/cello_prelude/walk.yaml`. The inversion is read only as the bass
  anchor's member (`bass`, on the hand roots).
- **The bar clock and the in-bar (beat-3) chord change.** Measured family-wide, not per model.
- **Figure vocabulary, seam sizes, leap and span, open-string role.** The line and style grammars.
- **Tempo, bowing, slurs, dynamics** — not in the corpus at all.
