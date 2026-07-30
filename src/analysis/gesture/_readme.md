# analysis / gesture

**Gesture analysis and the composer-character ruler.** A gesture is an abstract verb — a shape
with a coupled rhythm — and this package both mines a composer's gesture grammar from the
corpus and measures how well a generated piece sits inside that composer's region.

- `gesture_features.py` — the 29-dimensional gesture feature vector for a two-voice piece.
- `gesture_figures.py` — the frozen gesture alphabet and the per-voice figure classifiers.
- `gesture_grammar_figures.py` — bar-level generator-figure classifiers used while mining.
- `gesture_mine.py` — mine a composer's gesture grammar from a corpus DB.
- `gesture_regions.py` — load a composer's region: the gesture vectors of its two-voice pieces.
- `gesture_stats.py` — the region statistics behind the ruler.
- `gesture_ruler.py` — the ruler itself: a composer-character acceptance instrument.

## Outputs

A composer gesture-grammar YAML from the mining pass, and — from the ruler — a per-piece
character score against a composer region. The ruler is a provenance floor, not an ear: it
says whether a piece is in the right stylistic neighbourhood, never whether it is good.
