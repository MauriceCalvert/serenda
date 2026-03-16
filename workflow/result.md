## T2 Result: Rhythm Enumeration + CP-SAT Constants

### Code Changes

1. **`src/subject_generator/sg_constants.py`** -- appended 8 CP-SAT pipeline
   constants (KOPFMOTIV_TOP_K, SOLVER_TIME_LIMIT_MS, KOPFMOTIV_EXHAUST_LIMIT,
   FIGURE_WEIGHT, OSCILLATION_PENALTY, ASCENDING_BONUS, CONTRARY_MOTION_BONUS,
   OBLIQUE_MOTION_BONUS).

2. **`src/subject_generator/sg_rhythm_enum.py`** (new) -- two public functions:
   - `enumerate_rhythm_patterns`: returns all valid duration sequences for a
     zone, dispatching to running/dotted/suspensive/mixed helpers.
   - `classify_beats`: classifies note onsets as strong or weak via
     `sg_metre.is_strong_beat_onset`.

3. **`tests/sg_rhythm_enum_test.py`** (new) -- 10 check functions covering all
   spec tests, suspensive edge cases, mixed fallback, and infra stubs (L018,
   M006).

### Chaz Diagnosis (architectural only)

- Running patterns are deterministic single-element lists; no enumeration
  needed since equal-value fill has exactly one solution.
- Dotted patterns fill with long-short pairs (3/2 * base, 1/2 * base) plus
  optional remainder. Also typically one solution per zone.
- Suspensive patterns enumerate barline positions via `_barlines_in_zone` and
  merge the two notes straddling each barline into a tied 2*base duration. One
  pattern per internal barline.
- Mixed patterns enumerate 2^(n-1)-1 bar assignments (first bar always
  running, at least one suspensive). Each suspensive bar merges the last note
  of the previous bar with the first note of the current bar.
- Strong-beat filter applied only to running/dotted and only when the zone
  contains internal strong beat positions. Suspensive/mixed are exempt because
  barline ties intentionally avoid strong-beat onsets.
- All helpers assert VALID_DURATIONS membership and exact-sum invariants at
  construction time; the outer function re-asserts.
