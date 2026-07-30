# corpus

Everything that **builds and mines the corpus** — the DBs themselves live in `corpus/` at the
repo root (gitignored, main-checkout only); this package is the tooling around them.

- `build_canonical.cmd` — build the canonical Bach corpus. The chain runs entire or not at
  all, and the certify gate is its mandatory final phase.
- `run_extract_vocab.py` — rerun gesture extraction from the `.note` samples (never the DB)
  into `vocab/*_gestures.yaml`.
- `run_mini.py` — a smoke run of the head miner against the tiny test corpora.
- `pipeline/` — the head-gesture mining pipeline.
- `tools/` — the corpus writers: metadata prep, normalisation, sample generation, format
  conversion, and the canonical-corpus build.
- `vocab/` — the mined per-composer gesture vocabularies.
- `reference/` — the design notes behind the mining method.
- `research/` — the proof and method-validation experiments.
- `gesture_design.md`, `README.md` — the governing design and overview.

Note the division of labour: **musical** analysis (harmony, form, whole-piece structure) reads
the corpus DB; the `.note` samples are for **gesture** work only.

## Outputs

The corpus DBs, the per-composer `.note` sample sets, and the mined gesture-vocabulary YAML.
