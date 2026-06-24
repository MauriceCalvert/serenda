---
id: 88
slug: theory-constants-duplicated-with-drift-risk
severity: medium
scope: common/constants, figuration/gait_renderer, subject_generator, episode/episode_solver
rules: [A007]
blocked_by: []
disposition: open
---

# Music-theory constants are copied across files, bypassing the canonical home

## Repro

Several theory constants exist as local copies that can silently diverge
from the canonical value:

- `gait_renderer.py` `_CONSONANT_ABOVE_BASS = frozenset({0,3,4,7,8,9})` is a
  separate copy of `PIECE_CONSONANT_SEMITONE_CLASSES = {0,3,4,7,8,9}`
  (`common/constants.py`). If the checker's notion of consonance changes,
  the gait/ground bass guard will not follow.
- Perfect class `(0, 7)` is hardcoded inline at `figuration_renderer.py`
  and `gait_renderer.py` instead of `PIECE_PERFECT_SEMITONE_CLASSES`.
- `MAJOR_SEMITONES` / `MINOR_SEMITONES` are defined in `sg_constants.py`
  and re-defined verbatim in `subject_checker.py` and again (underscored)
  in `subject_scorer.py`.
- `MAJOR_SCALE_ST` / `MINOR_SCALE_ST` are defined in
  `subject_generator/harmony.py` and re-defined verbatim in
  `subject_writer.py`.
- `CONSONANT_INTERVAL_CLASSES` (`sg_constants.py`) is re-defined verbatim as
  `_CONSONANT_INTERVAL_CLASSES` in `subject_scorer.py`, which also carries
  verbatim copies of `harmony.safe_intervals_for_distance` /
  `combined_safe_intervals`.

Two constants also escaped their config dataclass: `solver.py`
`continuity_weight = 40` (a CP-SAT objective weight inline in the model
build while every sibling weight is threaded through `ObjectiveWeights`),
and the episode solver's local theory constants.

## Fix (canonical — tiered-by-reach, ruling 2026-06-24)

Each constant moves to the narrowest scope that covers its real reach:
cross-module / normative theory constants (consonance / perfect semitone
classes, the semitone and scale tables) consolidate at their single
canonical home and every other site imports it; single-module constants
stay module-private. Delete all verbatim copies and inline literals;
delete the duplicated `safe_intervals` helpers in `subject_scorer.py` and
import from `harmony.py`. Fold `continuity_weight` into `ObjectiveWeights`.

## Falsifiable guard

A test that greps the offending literals / duplicate definitions and fails
if a theory constant is defined in more than one module.
