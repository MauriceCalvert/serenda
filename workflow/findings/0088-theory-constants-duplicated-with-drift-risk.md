---
id: 88
slug: theory-constants-duplicated-with-drift-risk
severity: medium
scope: common/constants, figuration/gait_renderer, subject_generator, episode/episode_solver
rules: [A007]
blocked_by: []
disposition: implemented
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

## Resolution

Behaviour-preserving (engraved-score byte-identical; the byte-identity guard
stayed 6 passed / 1 skipped). Each copy was confirmed a verbatim-identical set
before collapse; every collapse keeps the consuming module's public name (via a
re-import or an alias) so no import surface changed.

- `gait_renderer._CONSONANT_ABOVE_BASS` (== `PIECE_CONSONANT_SEMITONE_CLASSES`)
  now aliases the canonical `common.constants` set; the renderer-local name is
  kept because `ground_renderer` imports it.
- The inline MIDI perfect literals `(0, 7)` in `figuration_renderer.py`
  (`_imperfect_above`, `_first_legal_bass`) and `gait_renderer.py` (the seam
  veto and the bass tie-break) now read `PIECE_PERFECT_SEMITONE_CLASSES`.
- `MAJOR_SEMITONES` / `MINOR_SEMITONES`: single home in `sg_constants.py`;
  `subject_checker.py` and `subject_scorer.py` import it (the underscored
  `_MAJOR_SEMITONES` / `_MINOR_SEMITONES` copies in the scorer are deleted and
  its `_semitone_for_degree` reads the canonical names).
- `MAJOR_SCALE_ST` / `MINOR_SCALE_ST`: single home in `harmony.py`;
  `subject_writer.py` imports it (the figuration family already imported the
  harmony copy).
- `CONSONANT_INTERVAL_CLASSES` and the `safe_intervals_for_distance` /
  `combined_safe_intervals` helpers: the underscored verbatim copies in
  `subject_scorer.py` are deleted; the scorer now imports
  `combined_safe_intervals` from `harmony.py` (its single home).
- `solver.py` `continuity_weight = 40` is now the
  `ObjectiveWeights.continuity_weight` field (default 40); the model build
  reads `ctx.objective_weights.continuity_weight`. Both `ObjectiveWeights(...)`
  construction sites omit it, so the default reproduces the frozen value.
- The episode solver's degree-class theory constants (`PERFECT_INTERVAL_CLASSES`,
  `TRITONE_PAIRS_MAJOR/MINOR`) are genuinely episode-package-private (re-used by
  `joint_tractability.py` / `episode_renderer.py` via import) and carried no
  inline duplication, so they stay module-private as the tiered-by-reach ruling
  directs; those importers still resolve.

No circular imports were introduced: every new edge points at a lower-level
module (`subject_checker`/`subject_scorer`/`subject_writer` -> `sg_constants` /
`harmony`, which depend only on `sg_constants` and stdlib).

Falsifiable guard shipped at `tests/theory_constant_single_home_test.py`: it
counts annotated definitions of each consolidated constant across `src/` and
fails if any has more than one home, forbids a reintroduced inline `(0, 7)` in
the figuration family, and carries a self-test proving the detector fires on a
duplicate (and does not miscount a re-import).
