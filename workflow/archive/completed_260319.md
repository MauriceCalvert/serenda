# Completed

## SG Performance, Sequenceability, Span, Dotted Notes | 2026-03-19

**Fortspinnung permutation blowup (perf):** Replaced `itertools.permutations`
(O(n!)) with direct construction for capped orderings — longest note placed at
evenly-spaced positions, rest sorted ascending. Uncapped path uses
next-permutation algorithm. CS rhythm candidates dropped from ~1700 to ~48.
New constant `MAX_CS_FORT_ORDERINGS = 5`.

**Sequenceability scoring (bugfix):** Old `score_pair_sequenceability`
transposed both voices by the same diatonic amount then checked for parallel
faults — but generic intervals are invariant under equal transposition, so
result was always 0 or 5. Replaced with count of distinct strong-beat
intervals (0–5). Invention pairs with seq=0 are hard-rejected (R8 gate).

**Cumulative span constraint (new):** Solver tracks pitch_level as auxiliary
CP-SAT variables. Constrains `max(pl) - min(pl) <= 7` (one diatonic octave
per zone). Prevents fortspinnung from accumulating ascending thirds into a
two-octave tessitura blowout. Applied to fort, kad, and CS contexts.

**Dotted durations:** Added 3/8 (dotted quarter) to VALID_DURATIONS. Rejected
3/16 (dotted sixteenth) — forces notes onto 32nd-note grid, not idiomatic.

**Bar-boundary check:** `_check_grid_alignment` now rejects any note whose
duration would cross a bar boundary. In practice this only affects dotted
durations starting on late beats (e.g., dotted quarter on beat 4 in 4/4).

**Docs:** Updated subject_generator.md spec, pair_design.md §11,
pair_rules.md §H. Merged pair_rules reference into spec as appendix.
Marked subject_algorithm.md as superseded.

---

