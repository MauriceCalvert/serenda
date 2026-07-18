## 2026-07-18 (23:59) — Finding 0171: retire vacuous stretto score + DRY checkers

Finding 0171 -- parts 1 (core) and 3 implemented, part 2 documented; the two
diagnostic-tool readers deferred to a new finding 0174.

PART 1 -- removed the vacuous score_stretto_viability end to end. It scored the
kopfmotiv stretto at offset = kopfmotiv length, where head [0,L) and follower
[L,2L) never overlap, so it always returned 1.0: a per-genre constant that could
not change the argmax. Removed the function + its call in subject_scorer.score,
the SubjectScore.stretto_viability field, the fugue/invention weight vectors 6->5
(sg_tunables.yaml + FUGUE_WEIGHTS/INVENTION_WEIGHTS count), the test readers
(subject_scorer_test), and the docs (grammar.md, domain.md, subject_scorer.md --
the last also had a stale 11-wide weight block, synced to the real 5-wide vectors).

PART 3 -- DRYed the two live "build two voices -> common offsets -> parallel
detect" copies onto ONE primitive, subject_checker_voices.pair_has_parallel_fault
(re-exported via the subject_checker facade). subject_scorer_stretto and
subject_scorer_harmony import it; objective_transform_counts._is_clean_pair is now
a thin polarity/onset adapter delegating to it -- behaviour byte-identical, the
sequence path preserved. The dead-library check_treatment (part 2 territory) left
untouched.

PART 2 -- the retired hand-authored SubjectPair library was DOCUMENTED, not
deleted (a ~15-file mass deletion is operator-scope). Grep confirmed the compose
path is 100% GeneratedSubjectPair; a module docstring at the head of
subject_library.py records it as a retained, intentional subject-YAML round-trip
tool retired from the compose path.

DEFERRED (finding 0174) -- the diagnostic-tool readers subject_stats.py and
tools/lab/subject_runner.py (+ tools/lab/static/index.html) were reverted to HEAD:
editing either .py tool trips the pre-commit lawcheck "any file you touch must
comply" rule, surfacing ~40 pre-existing L001/L016/L019 violations whose correct
fix is operator-scope. Neither tool is on the compose/test path; 0174 records the
dangling stretto_viability readers and the blocking legacy debt.

FALSIFIABLE ranking-invariance: before/after capture (fixed candidates) shows the
argmax unchanged (fugue index 0, invention index 2) with every overall dropping by
exactly the removed constant (fugue 0.30, invention 0.05). New tests
check_weight_vectors_are_five_wide (negative coverage) and
check_removed_stretto_term_preserves_argmax (argmax invariant to the constant, with
a varying-term negative control) added. Targeted pytest across all touched modules:
96 passed.
