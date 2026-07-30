# vendor / barok / diatonic / analysis

The **pattern-discovery algorithms** of the vendored diatonic package.

- `segmentation.py` — key segmentation for monophonic baroque melodies: split a line where the
  key changes, so patterns are compared within one tonal context.
- `siatec.py` — SIATEC pattern discovery over diatonic sequences (translational equivalence).
- `sequitur.py` — the Sequitur algorithm for hierarchical pattern discovery.
- `extractor.py` — pattern extraction from segmented pieces.
- `vocabulary.py` — the vocabulary builder: filtering and ranking the discovered patterns.

## Outputs

A ranked pattern vocabulary for a corpus, plus the raw discovered pattern sets.
