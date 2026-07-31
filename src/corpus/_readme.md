# corpus

Everything that **builds and mines the corpus** — the DBs themselves live in `corpus/` at the
repo root (gitignored, main-checkout only); this package is the tooling around them.

- `pipeline/` — the head-gesture mining pipeline.
- `tools/` — the corpus writers: metadata prep, normalisation, sample generation, format
  conversion, and the canonical-corpus build.
- `vocab/` — the mined per-composer gesture vocabularies.
- `reference/` — the design notes behind the mining method.
- `research/` — the proof and method-validation experiments.
- `gesture_design.md`, `README.md` — the governing design and overview.

**The entry points are not here.** Under A010 this package is library code, so everything
runnable lives in `tools/corpus/`: `build_canonical.cmd` (the whole build chain, certify
gate included), `canonical_build.py`, `canonical_reselect.py`, `canonical_certify_cli.py`,
`run_extract_vocab.py` (gesture extraction from the `.note` samples, never the DB),
`build_samples_cli.py`, `setmetadata_cli.py`, `ensure_vpiece_cli.py`, and the format
converters. `run_mini.py` is gone — it imported `corpus.pipeline.emit.write_candidates`,
which no longer exists anywhere, so it had not been runnable for some time.

Note the division of labour: **musical** analysis (harmony, form, whole-piece structure) reads
the corpus DB; the `.note` samples are for **gesture** work only.

## Outputs

The corpus DBs, the per-composer `.note` sample sets, and the mined gesture-vocabulary YAML.
