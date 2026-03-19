# Continue: Subject Generator Session

## What happened

Reviewed all files in `src/subject_generator/`. Wrote `src/subject_generator/rules.md` documenting every rule. Then iteratively improved the generator through discussion and implementation.

## Changes made (in order)

1. **Multi-seed pipeline** (`generate.py`, `constants.py`): `generate_n` now derives 6 seeds from `brief.seed`, runs the pipeline independently per seed, pools results, deduplicates by degree sequence. Constants: `SEED_COUNT=6`, `KM_TOP_K_PER_SEED=10`, `KOPFMOTIV_TOP_K=10`.

2. **Contour moved from kopfmotiv to full subject** (`kopfmotiv.py`): Removed `_check_contour` from `_passes_degree_filters`. Contour is still enforced in Phase 3 fortspinnung solver. Reason: a 3-note kopfmotiv can't express arch contour; the constraint was leaving only 1 degree sequence viable.

3. **VALID_DURATIONS narrowed** (`constants.py`): Now `{1/2, 1/4, 1/8, 1/16}`. Removed all dotted values (3/8, 3/16, 3/32), breve, semibreve, and 1/32. Reason: dotted values caused grid displacement where subsequent notes fell off the quaver grid.

4. **CS augmentation transforms removed** (`constants.py`, `transform.py`): `TRANSFORM_SAFETY_ORDER` reduced to `("inverted_redistribution", "inverted_same_rhythm")`. Removed `inverted_augmentation`, `retrograde_augmentation`, `augmentation_only` and their strategy map entries. Reason: augmented CS kopfmotiv consumed too much duration, leaving continuation cramped and producing slow-then-fast CS lines.

5. **Strategy A (cell assembly) removed** (`generate.py`): Deleted `_try_cell_assembly_for_zone` and `_has_junction_parallel`. CS fortspinnung is now always CP-SAT. Reason: cell assembly didn't check parallel fifths or variable intervals, causing post-hoc rejection at the pair quality gate. CP-SAT enforces all constraints at solve time.

6. **Zone-by-zone CS path removed** (`generate.py`): Deleted `_generate_cs_zone_by_zone` and `_compute_cs_closing_degrees`. `_generate_countersubject` now does a single full-duration CP-SAT solve with the transformed kopfmotiv as `prefix_degrees`. Reason: zone-by-zone fortspinnung was nearly always infeasible for 2-bar subjects (zones too short), and the full fallback was doing all the work anyway.

7. **Kopfmotiv rhythmic variety** (`rhythm_enum.py`): In `enumerate_km_rhythm_patterns`, uniform multisets (all durations equal) are rejected: `if len(set(ms)) < 2: continue`.

8. **Fortspinnung all permutations** (`rhythm_enum.py`): `_order_fortspinnung` now generates all distinct permutations of the multiset instead of just sorted ascending/descending. Safe because fort multisets are small (2-5 notes).

9. **Cell catalogue 3-5 notes** (`cells.py`): `_extract_cells_from_source` changed from `range(start + 2, n + 1)` to `range(start + 3, min(start + 6, n + 1))`. Min 3 notes (a 2-note cell is just an interval, no identity). Max 5 notes (beyond that it's a quotation, not a fragment).

10. **CS complementary notes_per_bar** (`generate.py`): `_complementary_notes_per_bar` is `(max(1, min-1), max(2, max-1))`. Was briefly changed to `max-2` but that made CS infeasible -- reverted to `max-1`.

11. **Logging** (`generate.py`): Per-seed detail (km candidates, phase 3 stats, CS internals, pair quality, rejections) demoted to DEBUG. INFO shows only: seed headers, pool summary, final results with `subject[N]: km=... fort=... kad=... dur=... cs1_transform=...`. Display level set to DEBUG in `subject_writer.py`.

12. **rules.md updated** to reflect all changes.

## Current state

- Pipeline runs, produces subjects with diverse kopfmotiv heads
- CS generation uses single full CP-SAT solve with transformed km prefix
- For 2-bar inventions at Jv=-7, the constraint space is very tight
- All 6 seeds produce identical harmonic skeleton `[I, V]` because `subject_length_bars=[2,2]` and `harmonic_rhythm=bar` gives only 2 slots with no interior variation
- Fortspinnung continuations tend to be identical across different kopfmotiv heads because the solver is deterministic and doesn't see the km

## Known issues not yet addressed

- **Identical continuations**: different kopfmotiv heads get the same fortspinnung+kadenz because the solver is deterministic and doesn't see the km
- **CS busyness**: CS `notes_per_bar` is `(min-1, max-1)` of subject's range, which can still match subject density. Further reduction causes infeasibility
- **2-bar invention is maximally constrained**: `subject_length_bars=[2,2]`, Jv=-7, stretto=expected, opening_degree=1 in C major leaves very little room. Widening to `[2,4]` would let multi-seed produce different-length subjects with richer harmonic skeletons
- **Kopfmotiv long-opening only**: no anacrusis/upbeat patterns possible. Discussed but not changed
- **Cells as absolute degrees**: discussed converting to interval-sequence representation for deduplication and transposition-invariance. Not implemented. One-sentence spec: "Store cells as interval-sequence + duration-sequence pairs, deduplicate by that key, and resolve to absolute degrees only when placing a cell into a specific harmonic context."

## Files modified

- `src/subject_generator/constants.py`
- `src/subject_generator/generate.py`
- `src/subject_generator/kopfmotiv.py`
- `src/subject_generator/rhythm_enum.py`
- `src/subject_generator/transform.py`
- `src/subject_generator/cells.py`
- `src/subject_generator/rules.md` (created)
- `tools/subject_writer.py` (logging level)
