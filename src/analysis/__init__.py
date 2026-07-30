"""The Baroque analysis harness (analysis_harness.md).

Reads a genre-coherent set of pieces from a composer corpus DB and mines its
structure / grammar / vocabulary. Musical analysis reads the corpus DB (CLAUDE.md
"Musical Analysis"); this package is that reader plus the extraction pipeline.

Import direction (A009): analysis -> gestures is allowed; nothing under src/ or
src/corpus/ may import analysis (it is upstream of composition, a one-way producer
of docs/ prose and data/grammars/ YAML).
"""
