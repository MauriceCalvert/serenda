# grammars/cello_prelude

**The solo-cello prelude's promoted grammar** — build stage S0 of `docs/Tier3_Design/cello_prelude.md`
§8.9, under operator ruling **R7** (*promote at S0, with a test proving each promoted number
reproduces its mined source*).

Nothing here is authored. Every number is a **verbatim copy of a leaf in
`data/mined/cello_preludes/`**, and `tests/analysis/cello_prelude_grammar_test.py` re-opens the
mined file named in each entry's `source:` and asserts the two agree. A number that cannot be
traced to a mined leaf does not belong in these files — if the design doc states it and the mined
YAML does not carry it, it stays in the doc.

## The files (four grammars and their M007 companions)

Design sections are `cello_prelude.md`'s, except the four `form_*` files, whose sections are
`cello_prelude_rules_layer.md`'s.

| File | What it decides | Design section |
|---|---|---|
| `archetypes.yaml` | **layer 0 — the genre's TWO whole forms** (`spun`, `sequential`), split on the sequence count. A piece draws one and realises it; its LENGTH is the sum of the phases drawn, never a quantity drawn first. `closes_over` is the degree its closing PEDAL stands on, read off the closing phase's own name, and it is what decides whether the closing block is also the home-dominant one the apex sings over. **Supersedes `form_phases.yaml`'s tiling**, whose bars-per-phase band spanned a gap containing no prelude | rules_layer §9 |
| `devices.yaml` | the HARMONIC devices (R10 S10) — a period-2 run, two root-motion classes alternating. **A falling fifth is the spine of 17 of 19 runs (10/10 hand-read, 7/9 machine-read)**, so draw the spine and a partner — but BWV 1010 writes two runs without one, and one of those is firm at every root. Per archetype: `sequential` is a third of its bars by device coverage where `spun` is a quarter. NOT the melodic sequence the archetypes split on | rules_layer §10 |
| `form.yaml` | layer 1 — the FORM's seven laws (exactly three pedal blocks; the close opens on the last of them; the apex inside a home-dominant one; the apex ceiling; the two-octave final sonority; the positional phase vocabulary; tonic to tonic) and the frame, being the metre and the figure window | rules_layer §3.1 |
| `form_arc.yaml` | its M007 companion — the tonal arc: first departure, final return, home share, and the key regions with their two distance ceilings | rules_layer §3.2 |
| `form_phases.yaml` | its second companion — the phase tiling (count, bars per phase, the pooled length histogram with its floor and ceiling) and the close's length | rules_layer §3.2 |
| `form_pedals.yaml` | its third companion — where the three blocks sit, how long they run, and the home-dominant pedal measured over every spec block rather than one per piece | rules_layer §3.2 |
| `surface.yaml` | the SURFACE rules (R10 S4) — four per-piece scalars (`hold`, `conjunctness` PINNED at the conjunct end, `weave_mode`; `tie` is blocked) and the family constants around them: move size, the bass clock, the weave head and the gap spread. The layer that serves COMPOUND MELODY — the clock is its metrical half, `conjunctness` its registral one | `cello_prelude.md` S22 |
| `walk.yaml` | layer 2 — the bar clock, which chord members must sound, the bass anchors and the phase degrees | §8.3 |
| `walk_degrees.yaml` | its M007 companion — the degree-transition grammar, the root motion and the chains | §8.3 |
| `walk_free.yaml` | MOVED (2026-09-25) byte-identical to `data/grammars/bowed_prelude/`, where both solo-line preludes read it (`cello_prelude_passage.md` S5.3): the walk's own FREE grammar (moves and holds outside the devices, at the downbeat), and the applied-dominant shares before a falling fifth. Bach's per-model downbeat grid, the retired S3a gate's reference, was stripped from it with the model plans (`cello_prelude_passage.md` S7.10) | §8.11, §8.12 |
| `walk_bass.yaml` | its third companion — the family's bass-anchor habits: the band the anchors live in, how a bar line reaches a free anchor (by the member it reaches) or enters a fixed one, the sizes of the lines, the pedal blocks on their open strings and the final on its lowest octave (the model's own member counts are in its model file) | §8.13 |
| `line.yaml` | layer 3 — the graded tile distance, the exact-repeat rule, the re-fit and what a tile opens on | §8.4 |
| `line_seam.yaml` | its M007 companion — the seam (with `sizes_by_context`, every seam the family made by signed size), the leap anchored to slot 0 and the scale-run joins | §8.4, §8.14 |
| `line_cells.yaml` | layer 3 at the FAMILY's own grain (the notated beat) — the shape vocabulary a new shape is drawn from, per phase type and bar position (ruling **R8**) | §11, §12 |
| `line_moves.yaml` | its M007 companion — how one cell moves to the next at that grain, and the RETURN to the cell two back | §11.3, §12 |
| `line_realise.yaml` | its second companion — how a shape becomes pitches (the opening member, the chord-tone share per slot, each profile token's size in diatonic steps, the span) and the seams at that grain | §11.2, §12 |
| `style.yaml` | the cello idiom AS STYLE (R2) — step sizes, the jump off the bass, the span of a tile, the compass | §2.12 |
| `style_open_strings.yaml` | its M007 companion — the open-string ROLE law and the pedal tones | §2.12 |
| `_population.yaml` | the slice's POPULATION (the catalogue numbers the piece-free valve refuses in a `value`, BWV 1006–1012). The instrument is not restated: it is the one the genre's consort binds. Read by the valve only; it moves no note | `violin_prelude.md` §11.7 |

A file splits into a companion in this directory at about 200 lines (M007); the test walks **every**
`*.yaml` here but the slice's own `_`-prefixed declaration, so a split never drops a number from the gate.

Layer 1 used to be absent from this directory: R4 gave each piece one named model and those files
live at `data/models/cello_prelude/`. **R10 retires that** (`cello_prelude_rules_layer.md`) — the
form is a rule like every other layer, and the four `form_*` files above are it. The model files are
still on the compose path until stage S3 cuts them; the acceptance test for that stage is that the
directory can be deleted and a prelude still composes.

**No file here may name a piece where the composer can read it** — not as a mapping key, not inside
a `value`. `preludes:`, `source:` and a prose `note:` are provenance and stay legal, because a
generator draws from `value` and cannot read English.
`tests/analysis/cello_prelude_rules_piece_free_test.py` enforces it over every slice that declares its
population in a `_population.yaml` (the numbers it refuses are that file's `catalogue`), and carries the eight files
promoted before R10 that are still keyed by named piece as a list that may only SHRINK: a file that
comes clean fails the test until it is struck off.

## Which preludes a number comes from

R1 makes the family BWV 1007, 1008 and 1009; **R5 builds the two major models first (1007 and
1009)**, so those two carry the per-model tables. A family-pooled number includes 1008 and is
marked: every sourced entry carries a `preludes:` list, or inherits one from the nearest mapping
above it that has one. Read it before using a number for a major piece.

## The entry contract (what the test enforces)

A **sourced entry** is any mapping carrying both `value` and (`source` or `sources`):

```yaml
falling_fifth_V_to_I:
  value: 24
  source: [chains.yaml, family, transitions_hand_roots, major_regions, from, V, to, I]
```

- `value` — the mined leaf, **verbatim**. Rounding is forbidden: the mined file's own precision is
  the stated precision, and the test compares for equality. A `value` may be a scalar, a list or a
  whole mapping (a distribution is promoted as one entry and compared element by element).
- `source` — a path: the mined **file name** first, then one key (or list index) per level. A path
  that does not resolve is a failure, not a miss.
- `source_base` — on any mapping: a file-plus-prefix every descendant entry's `source` is appended
  to. An entry whose own `source` starts with a `*.yaml` name ignores the base and is absolute.
- `sources` + `combine: sum` — for a family number the mined data holds only per prelude. The test
  sums the named leaves (integers only) and asserts the promoted value equals the sum.
- `preludes` — the works behind the number, on the entry or inherited from above.
- `hand_read` — the subset of `preludes` whose root grid a **musician verified** (`_HAND_ROOTS`).
  The rest are machine-read (`_READ_ROOTS`, each position flagged `firm` or `open`), so a number
  carrying this key rests partly on a reading nobody has checked by ear. Omit it where every
  prelude behind the number is hand-read.
- `basis` — `hand`, `meas` or `reader`, the confidence tag of `cello_prelude.md` §0. **A `reader`
  entry rests on the M2 chord reader (0.63 strict / 0.67 on roots): it is context, never a rule.**
- `note` — prose. Prose and structure may not carry a bare number: outside `schema_version`, every
  number in these files is the `value` of a sourced entry, and the test walks the tree to prove it.

## Regenerating

The mined files regenerate from the corpus (`tools/mine_cello_prelude_*.py --db <main>\corpus\canonical.db`),
and each entry's `corpus:` stamp pins this grammar to the generation it was promoted from. If a
re-mine moves a number, the test fails and the promotion is re-done deliberately — that is the
point of the promotion step, exactly as `data/grammars/_readme.md` describes for `close_shape.yaml`.
