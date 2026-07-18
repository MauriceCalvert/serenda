---
id: 171
slug: retire-subjectpair-and-vacuous-stretto-score
severity: low
disposition: implemented
scope: subject_generator
rules: [A007]
blocked_by: []
---

# Retire the SubjectPair library tooling, the vacuous score_stretto_viability, and DRY the stretto checkers

Surfaced while porting andante's stretto-delay criterion (subject_stretto.py). Three
related cleanups were scoped but deliberately DEFERRED, because each touches subject
SELECTION / weights / the retired-library subsystem and would have ballooned an
ear-gated fix:

## 1. `score_stretto_viability` is vacuous dead weight

`subject_generator.subject_scorer_stretto.score_stretto_viability` scores the kopfmotiv
stretto at `km_stretto_offset` = the kopfmotiv LENGTH. At that offset the head and its
delayed copy never overlap (head is `[0, L)`, follower `[L, 2L)`), so
`find_common_offsets` is empty and it ALWAYS returns 1.0. It is a constant term in the
fugue/invention weight vectors -- it cannot change ranking. Remove it: the function, its
call in `subject_scorer.score`, the `SubjectScore.stretto_viability` field
(`common/domain_subject.py`), the fugue/invention weight vectors 6->5
(`data/rules/sg_tunables.yaml` + `subject_scorer.FUGUE_WEIGHTS/INVENTION_WEIGHTS`), and
its readers in the tools (`subject_stats.py`, `tools/lab/subject_runner.py`) and tests
(`subject_scorer_test.py`). Removal is ranking-invariant (a constant drops out).

## 2. Retire the hand-authored `SubjectPair` library tooling

The composition path is 100% `GeneratedSubjectPair`; `SubjectPair` survives only in the
retired hand-authored-library tooling (`subject_library*.py`, `subject_checker_treatments`
/`subject_checker_cells`, `subject_library_cs2/validation/yaml/consonance`), the
`subject_writer_cli`/`subject_stats` CLIs, and their tests. `entry_planner.py` already
says the library "is retired". Decide: delete the subsystem (~15 files + tests), or keep
it as an intentional subject-YAML round-trip tool and DOCUMENT that. Do not leave it as
undocumented dead weight next to the live type.

## 3. DRY the remaining stretto/parallel checkers

There are still parallel copies of the "build two voices -> find common offsets -> detect
parallels" probe: `subject_scorer_stretto.pair_has_parallel_fault`,
`objective_transform_counts._is_clean_pair`, and the dead-library
`subject_checker_treatments.check_treatment`. Fold the live ones onto
`subject_stretto.stretto_overlap` machinery (or a shared primitive) so "a clean stretto"
means the same in one place (A007). `_is_clean_pair` also serves the SEQUENCE check
(`count_transposable_levels`), so factor carefully.

## Falsifiable check

After (1): every fugue/invention subject's `overall` score shifts by exactly the removed
constant weight and the SELECTED subject for a fixed seed is byte-identical (the removal
must not change which subject wins).

## Resolution

Parts 1 (core) and 3 IMPLEMENTED; Part 2 DOCUMENTED (delete deferred as
operator-scope). Part 1's TWO diagnostic-tool readers were DEFERRED to a new
follow-up finding 0174 (skipped-with-diagnosis, see below).

### Part 1 -- removed the vacuous `score_stretto_viability` (ranking-invariant)

`score_stretto_viability` scored the kopfmotiv stretto at offset = the kopfmotiv
length, where head `[0, L)` and follower `[L, 2L)` never overlap, so it always
returned 1.0 -- a per-genre constant that could not change the argmax. Removed end to
end:

- the function (`subject_scorer_stretto.py`) and its call in `subject_scorer.score`;
- the `SubjectScore.stretto_viability` field (`common/domain_subject.py`);
- the fugue/invention weight vectors 6->5 (`data/rules/sg_tunables.yaml` +
  `subject_scorer.FUGUE_WEIGHTS`/`INVENTION_WEIGHTS` `count=` and the priority
  comments): fugue drops its component[0] weight (0.30), invention drops its
  component[5] weight (0.05);
- the test readers (`subject_scorer_test.py`: import, in-range assert, the three
  `check_score_stretto_viability_*` tests, and the two `check_score_overall_weighted*`
  hand-sums rewritten to 5 terms);
- the docs stating the old behaviour (`docs/Tier1_Normative/grammar.md`,
  `docs/Tier4_Specs/domain.md`, `docs/Tier4_Specs/subject_scorer.md` -- the last also
  had a stale 11-wide weight block, synced to the real 5-wide vectors).

DEFERRED (skipped-with-diagnosis -> finding 0174): the two diagnostic-tool readers
`subject_stats.py` and `tools/lab/subject_runner.py` (+ the `tools/lab` UI reader
`static/index.html`) were reverted to HEAD rather than updated. Editing either `.py`
tool trips the pre-commit lawcheck's "any file you touch must comply" rule, surfacing
~40 PRE-EXISTING L001/L016/L019 violations (30 library `print()`s, optional-import
and per-seed-guard `try/except`, non-ASCII) whose correct fix is a behaviour-touching,
operator-scope cleanup far outside this finding's bounded scope. Neither tool is
imported by `src/` or the test suite, so the deferred readers are a latent runtime
fault in manually-invoked tooling only (no compose-path or test impact); finding 0174
records the dangling references and the blocking legacy debt.

### Part 3 -- DRYed the live stretto/parallel checkers onto ONE primitive (A007)

The two live "build two voices -> common offsets -> parallel detect" copies now route
through a single definition, `subject_checker_voices.pair_has_parallel_fault`
(re-exported via the `subject_checker` facade):

- moved the probe out of `subject_scorer_stretto` into `subject_checker_voices`;
  `subject_scorer_stretto` and `subject_scorer_harmony` import it from the facade;
- `objective_transform_counts._is_clean_pair` is now a thin polarity/onset adapter
  delegating to the same primitive -- behaviour byte-identical (no-overlap -> clean;
  the SEQUENCE path via `count_transposable_levels` keeps `follower_offset=0`,
  `stretto_offset=None` exactly as before), so `check_treatment` (dead library) was
  left untouched.

### Part 2 -- SubjectPair library DOCUMENTED, not deleted

Grep confirmed the live composition path is 100% `GeneratedSubjectPair`
(`entry_planner.py` plans over it and already states the hand-authored library "is
retired"); `SubjectPair` survives only in `subject_library*.py`, the checker/CLI
tooling and their tests. Rather than an autonomous ~15-file mass deletion
(operator-scope), a module docstring at the head of the primary module
`subject_library.py` records it as a RETAINED, intentional subject-YAML
round-trip tool retired from the compose path, citing this finding.

### Falsifiable ranking-invariance check (E007/E008)

- Before/after capture (fixed hand-built candidates, one fugue + one invention brief):
  argmax unchanged (fugue index 0, invention index 2); every `overall` dropped by
  exactly the removed constant (fugue 0.30, invention 0.05) -- e.g. fugue
  `[0.9167, 0.747, 0.88, 0.755] -> [0.6167, 0.447, 0.58, 0.455]`.
- New targeted tests in `subject_scorer_test.py`:
  `check_weight_vectors_are_five_wide` (negative coverage: fails if a 6th weight is
  re-added) and `check_removed_stretto_term_preserves_argmax` (re-adding the constant
  to every candidate preserves the argmax, with a per-candidate varying-term negative
  control that flips it, proving the check is falsifiable). The two rewritten
  `check_score_overall_weighted*` tests assert `overall` equals the exact 5-term sum,
  so a re-summed 6th term would fail them.
- `python -m pytest tests/subject_scorer_test.py tests/subject_checker_test.py
  tests/sg_objective_test.py tests/sg_objective_pair_test.py tests/subject_library_test.py
  tests/stretto_delay_test.py tests/inversion_stretto_test.py
  tests/generate_stretto_rank_test.py -q` -> 96 passed.
