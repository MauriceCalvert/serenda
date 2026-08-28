# analysis / features

**Feature extraction over a work-set** — the numeric surface the rest of the harness compares
pieces on.

- `feature_types.py` — the per-piece feature record, kept in its own module so the contract is
  importable without the calculators.
- `feature_calc.py` — the per-voice and per-piece calculators.
- `feature_calc_inner.py` — the INNER-voice calculators (R3.1): register-band separation,
  recessive prominence, and presence/tacet for the streams between the outer pair.
- `features.py` — the driver: run the calculators across a work-set, with work-set dedup.

## Outputs

An in-memory list of per-piece feature records, and — when run from the command line — a JSON
dump of those records.
