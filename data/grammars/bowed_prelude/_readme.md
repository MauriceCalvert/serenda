# data/grammars/bowed_prelude/ — the shared harmony of the bowed solo preludes

The harmonic walk both solo-line preludes follow (`docs/Tier3_Design/cello_prelude_passage.md` S5.3). Each
genre names this slice as its `walk_grammar:` (`data/genres/violin_prelude.yaml`,
`data/genres/cello_prelude.yaml`); every other rule file of a genre is its own `plan_models:` slice's.

| File | What it is |
|---|---|
| `walk_free.yaml` | the free walk (moves and holds outside a static pedal, at the downbeat) and the applied-dominant shares before a falling fifth, hand-read over BWV 1007/1, 1008/1 and 1009/1 and promoted VERBATIM from `data/mined/cello_preludes/census.yaml` (R7; `tests/analysis/bowed_prelude_grammar_test.py`). Moved here byte-identical from `data/grammars/cello_prelude/` (2026-09-25) |
| `_population.yaml` | the population, declared once: `catalogue` for the piece-free valve, `harmony` for the record |

**The byte rule.** A change to `free_grammar` or `applied` moves notes of BOTH preludes: every such change
carries the violin byte-identity screen and a cello screen. A change to the headers or `corpus.stamp` moves
none (nothing on the compose path reads them). The file once carried Bach's per-model downbeat grid
(`downbeats:`, the retired S3a gate's reference) and `models_built_first`; both left with the model plans, which
moved no note (`cello_prelude_passage.md` S7.10), and the file came clean under the piece-free valve.

**The owed re-mine.** `corpus.stamp` is the 2026-09-17 generation; the canonical DB is the 2026-09-23 build. Re-mining
and re-promoting the harmony (with BWV 1006/1) is the violin's V4 work, never a cello stage.

## The entry contract (what the promotion test enforces)

Every number in a promoted grammar is a verbatim copy of a leaf in `data/mined/cello_preludes/`, and
`tests/analysis/bowed_prelude_grammar_test.py` re-opens the mined file named in each entry's `source:` and asserts
the two agree (ruling R7). A number that cannot be traced to a mined leaf does not belong in a promoted file.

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
  number in a promoted file is the `value` of a sourced entry, and the test walks the tree to prove it.

The mined files regenerate from the corpus (`tools/mine_cello_prelude_*.py --db <main>\corpus\canonical.db`), and
each entry's `corpus:` stamp pins the grammar to the generation it was promoted from. If a re-mine moves a number,
the test fails and the promotion is re-done deliberately — the point of the promotion step, exactly as
`data/grammars/_readme.md` describes for `close_shape.yaml`.
