# Corpus

The package builds the local corpus databases and derives opening and subject extracts. Bach uses `corpus/canonical.db`. Scarlatti uses the canonical schema in `corpus/scarlatti.db`. Other composer databases keep the legacy schema.

| Where | Job |
| --- | --- |
| `tools/canonical/` | Builds the canonical database and runs its final certification. |
| `tools/` | Prepares metadata and produces samples, subject extracts and format conversions. |
| `pipeline/` | Extracts head gestures from the note samples. |
| `vocab/` | Holds the resulting gesture vocabularies. |
| `reference/` | Explains the extraction method. |

The runnable entry points live under `tools/corpus/` at the repository root. Run `build_canonical.cmd` from the main checkout for the full build. Use `build_samples_cli.py` for opening samples and `build_subjects_cli.py` for subject extracts. Structural and harmonic analysis reads the database. The extracts serve gesture work.
