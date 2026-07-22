"""The shared grammar engine (analysis_harness.md move E).

A grammar-genre is `data/grammars/<name>/` (the four-layer YAML stack) + a
`src/grammar/figures/<name>/` package (the genre figures, registered into the
engine-owned registry) + one registry entry. The engine here is genre-agnostic:
it interprets the deep stack (skeleton math, stretch-fit seed-draw, the bar-cursor
walk, emission primitives) and never imports a genre. `ritornello` is the first
re-homed grammar (the falsifiable proof, S7.3).
"""
