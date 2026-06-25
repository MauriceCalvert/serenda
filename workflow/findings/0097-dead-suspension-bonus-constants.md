---
id: 97
slug: dead-suspension-bonus-constants
severity: low
scope: subject_generator/sg_constants, data/rules/sg_tunables, subject_generator/rules.md
rules: [A007, L017]
blocked_by: []
disposition: open
---

# Dead SUSPENSION_*_BONUS constants duplicate the live cs_weights values at a stale magnitude

## Repro / evidence

Surfaced while building #0092 (restoring the suspension reification). The
project has TWO independent sets of suspension-bonus values:

1. **The live ones** -- `data/rules/cs_weights.yaml`
   (`suspension_chain_bonus: 60`, `suspension_individual_bonus: 40`), loaded by
   `countersubject._load_cs_weights()` and threaded into `CounterpointWeights`.
   These are what the CS solve actually optimises toward (and what #0092 now
   makes fire).

2. **Dead duplicates** -- `sg_constants.SUSPENSION_CHAIN_BONUS` /
   `SUSPENSION_INDIVIDUAL_BONUS` (sg_constants.py:239-240), loaded from
   `sg_tunables.yaml` (`suspension_chain_bonus: 40`,
   `suspension_individual_bonus: 20`). `grep -rn 'SUSPENSION_CHAIN_BONUS|
   SUSPENSION_INDIVIDUAL_BONUS' src/ --include='*.py'` shows these names are
   referenced ONLY by their own definition in sg_constants.py -- no production
   module imports them. They are dead code.

The two sets even DISAGREE: the dead constants say 40/20, the live YAML says
60/40, and `src/subject_generator/rules.md:200-201` documents the values as
"20" (individual) and "40" (chain) -- matching the dead constants, NOT the live
cs_weights. So the documentation states a magnitude the engine does not use.

## Why it matters

A007 / L017: a value shared by two sites must have a single source of truth.
Here the suspension bonuses live in two YAML files and one constants module, at
two different magnitudes, with the docs pointing at the dead pair. A future
reader (or a calibration sweep) editing `sg_tunables.yaml`'s suspension entries
would change NOTHING in the engine -- the live knob is `cs_weights.yaml`. This
is the exact silent-deadness class as #0096 (OBLIQUE_MOTION_BONUS): a wired-
looking constant that the pipeline ignores.

This is NOT made live by #0092 (which reads the cs_weights path), so it is a
separate cleanup, filed not fixed -- mirroring the #0096 disposition.

## Resolution path

Pick the single source of truth (the live `cs_weights.yaml` pair) and:
- delete the dead `SUSPENSION_CHAIN_BONUS` / `SUSPENSION_INDIVIDUAL_BONUS`
  constants and their `sg_tunables.yaml` entries, OR collapse the two YAML
  files' suspension entries to one loader; and
- update `src/subject_generator/rules.md` to state the live magnitudes (40
  individual / 60 chain) rather than the stale 20/40.

Byte-safe: the dead constants do not reach any solve, so removing them cannot
change the engraved `.note` (guard-verifiable).
