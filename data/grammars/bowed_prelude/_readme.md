# data/grammars/bowed_prelude/ — the shared harmony of the bowed solo preludes

The harmonic walk both solo-line preludes follow (`docs/Tier3_Design/cello_prelude_passage.md` S5.3). Each
genre names this slice as its `walk_grammar:` (`data/genres/violin_prelude.yaml`,
`data/genres/cello_prelude.yaml`); every other rule file of a genre is its own `plan_models:` slice's.

| File | What it is |
|---|---|
| `walk_free.yaml` | the free walk (moves and holds outside a static pedal, at the downbeat) and the applied-dominant shares before a falling fifth, hand-read over BWV 1007/1, 1008/1 and 1009/1 and promoted VERBATIM from `data/mined/cello_preludes/census.yaml` (R7; `tests/analysis/cello_prelude_grammar_test.py`). Moved here byte-identical from `data/grammars/cello_prelude/` (2026-09-25) |
| `_population.yaml` | the population, declared once: `catalogue` for the piece-free valve, `harmony` for the record |

**The byte rule.** A change to `free_grammar` or `applied` moves notes of BOTH preludes: every such change
carries the violin byte-identity screen and a cello screen. A change to the headers or `corpus.stamp` moves
none (nothing on the compose path reads them). The file once carried Bach's per-model downbeat grid
(`downbeats:`, the retired S3a gate's reference) and `models_built_first`; both left with the model plans, which
moved no note (`cello_prelude_passage.md` S7.10), and the file came clean under the piece-free valve.

**The owed re-mine.** `corpus.stamp` is the 2026-09-17 generation; the canonical DB is the 2026-09-23 build. Re-mining
and re-promoting the harmony (with BWV 1006/1) is the violin's V4 work, never a cello stage.
