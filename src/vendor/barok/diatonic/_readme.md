# vendor / barok / diatonic

The vendored **diatonic analysis package** — pattern discovery over monophonic baroque melodies
expressed in diatonic (scale-degree) terms rather than in semitones, so a pattern survives
transposition and mode change.

- `core/` — the representation: notes, keys, patterns.
- `analysis/` — segmentation and pattern discovery (SIATEC, Sequitur), extraction and
  vocabulary building.
- `data/` — corpus, piece wrapper and MIDI IO.
- `utils/` — accidental helpers.
- `config.py` — the package's configuration.

Its design rationale is written up in `corpus/reference/diatonic_design.md`.

## Outputs

Discovered patterns and a ranked pattern vocabulary for a corpus.
