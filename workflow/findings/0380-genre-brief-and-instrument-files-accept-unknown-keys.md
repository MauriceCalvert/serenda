---
id: 380
slug: genre-brief-and-instrument-files-accept-unknown-keys
severity: medium
disposition: open
scope: brief, playability
rules: [L021, A003]
blocked_by: []
---

## Problem

Genre, brief and instrument files accept keys that no code reads, so a typo or a retired knob rides
through silently -- the failure L021 ("throw at source with a message naming what failed") exists to
make impossible.

- **Genre YAML and briefs.** `brief_resolver_genre._RETIRED_KNOBS` (`src/brief/brief_resolver_genre.py:35`)
  refuses three retired knobs by name (`figure_trading`, `harmonic_shape`, `da_capo`). Any other
  unread key is accepted. Legal keys are read in three places -- the genre YAML, the merged
  genre+brief dict, and the driver's brief dict -- and `tension_curve` is a live driver key, so no one
  reader holds the whole legal set.
- **Instrument YAML.** `validate_instrument_data` (`src/playability/playability_schema_loader.py:38`)
  checks `name`, `actuators`, `range`, `max_simultaneous`, the breath keys, `reach` and
  `harmonics_fundamental`, and refuses no undeclared key. `gm_program` and `tessitura_low` /
  `tessitura_high` are read by `driver_scoring` (`:79`, `:91-92`, `:137`, `:146-147`) but never
  validated at load: `Instrument.__post_init__` asserts the tessitura bounds only when a piece
  composes, and `gm_program` is `int()`-cast with no 0-127 check.

## Repro

```
git grep -n "_RETIRED_KNOBS" -- src/brief
git grep -n "gm_program\|tessitura_" -- src/driver_scoring.py src/playability/playability_schema_loader.py
```

Add a misspelt knob (`figure_tradng: true`) to a copy of a genre YAML and compose it: it composes.
Add `gm_progam: 40` to a copy of an instrument YAML and pass it to `validate_instrument_data`: it is
accepted.

## Ruling (operator, 2026-09-15)

Refuse unknown keys (survey tranche B, question 2), with one allowlist per file kind, owned by the
code that reads it:

- **Genre YAML and briefs:** the union of the keys the brief resolvers, `resolve_knobs` and the
  driver's brief dict read, `tension_curve` included. The refusal names the file, the key and the
  legal set, and keeps `_RETIRED_KNOBS`' "why it was retired" message for the retired names.
- **Instrument YAML:** `validate_instrument_data` refuses an undeclared key and gains `gm_program`
  (int, 0-127) and `tessitura_low` / `tessitura_high` checks at load.

Every allowlist ships a must-reject fixture (E007).

## Why its own session

Enumerating the legal set means reading every reader across `brief/`, `composition_model/` and the
driver, and shipped YAMLs will surface keys that are present but unread; each needs a decision
(retire the key, or wire it). That is wider than the survey close-out that asked the question.
