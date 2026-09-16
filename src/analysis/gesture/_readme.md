# analysis / gesture

**Gesture analysis and the composer-character ruler.** A gesture is an abstract verb — a shape
with a coupled rhythm — and this package both mines a composer's gesture grammar from the
corpus and measures whether a composed set of pieces sits inside that composer's region.

- `gesture_features.py` — the 29-dimensional gesture feature vector for a two-voice piece.
- `gesture_figures.py` — the frozen gesture alphabet and the per-voice figure classifiers.
- `gesture_grammar_figures.py` — bar-level generator-figure classifiers used while mining.
- `gesture_mine.py` — mine a composer's gesture grammar from a corpus DB.
- `gesture_regions.py` — load a composer's region: the gesture vectors of its two-voice pieces,
  unkeyed (`load_region`) or keyed by unit (`region_by_unit`).
- `gesture_signed_region.py` — Bach's region read with his written-out ornaments signed, the
  composer's own vocabulary (through `analysis.io.canonical_stream`).
- `gesture_note_set.py` — a composed set: the vectors of every `.note` in a compose `--out`
  directory, each tonic read from its `.brief`.
- `gesture_stats.py` — the region statistics behind the ruler.
- `gesture_ruler.py` — the ruler itself: does a composer pair separate, order-borne?
- `gesture_floor.py` — the FLOOR: is a composed set nearest Bach's region, and no farther from
  his centre than his own farthest genre is? (`docs/Tier3_Design/gesture_floor.md`)

## Outputs

A composer gesture-grammar YAML from the mining pass; from the ruler, a separation report for a
composer pair (`tools/analysis/gesture_ruler_cli.py`); from the floor, PASS or FAIL for a
composed set, with its evidence (`tools/analysis/gesture_floor_cli.py`). Both are provenance
floors, not ears: they say whether music sits in the right stylistic neighbourhood, never whether
it is good, and neither is ever a generation objective (operator ruling 2026-07-11).
