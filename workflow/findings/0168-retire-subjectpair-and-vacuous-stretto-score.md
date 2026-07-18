---
id: 168
slug: retire-subjectpair-and-vacuous-stretto-score
severity: low
disposition: open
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
