# Result: CS Rhythm Pre-filtering

## Code Changes

### 1. `sg_constants.py`
- Added `CS_RHYTHM_CANDIDATES_MAX: int = 50`

### 2. `sg_rhythm_enum.py`
- Added `score_rhythmic_complementarity(fixed_durations, cs_durations, zone_onset) -> float`
- Computes onset sets for all fixed voices and the CS candidate
- Excludes the shared first onset (zone_onset)
- Returns fraction of non-trivial CS onsets that do NOT coincide with any fixed-voice onset
- Single-onset CS returns 0.0

### 3. `sg_generate.py`
- Imported `CS_RHYTHM_CANDIDATES_MAX` and `score_rhythmic_complementarity`
- In `_solve_best_cs_safe`: after assembling the combined CS rhythm pool, sorts by complementarity score descending and truncates to 50 candidates
- Logs before/after count

### 4. `sg_rhythm_enum_test.py`
- `check_complementarity_no_overlap`: subject [1/4]*4, CS [1/8]*8 -> score > 0.5
- `check_complementarity_full_overlap`: identical rhythms -> score = 0.0
- `check_complementarity_single_onset`: CS = [1/1] -> score = 0.0

## Bob's Assessment

The countersubject selects rhythmic candidates by how well they fill the gaps in the subject's rhythm. When the subject holds a crotchet, the CS attacks with quavers in between. The combined texture has two independent rhythmic streams -- attacks interleave rather than pile up on the same beats.

1. **Rhythmic contrast (Principle 2):** Yes. The filter selects for onset non-coincidence. The top candidates are those whose attacks fall between the subject's.
2. **Tension and release (Principle 1):** Interleaving onsets create a continuous rhythmic surface. Tension builds through combined density; release comes when both voices align at structural beats.
3. **Speed:** At most 50 solver calls instead of 1400+, well under 30 seconds.

## Chaz's Diagnosis

- `score_rhythmic_complementarity` at `sg_rhythm_enum.py:163` computes onset sets via cumulative sums, excludes zone_onset, counts non-coincident fraction. O(n) in total onset count.
- `_solve_best_cs_safe` at `sg_generate.py:454` sorts the combined pool descending by complementarity, truncates to `CS_RHYTHM_CANDIDATES_MAX`. The dedup set ensures no duplicate rhythms enter the pool.
- Cap of 50 on a typical 1476-pattern pool retains top 3.4%. Single-onset and fully-overlapping rhythms sort to the bottom and are eliminated.
- The scoring function uses only onset arithmetic -- no solver calls, no new dependencies.
