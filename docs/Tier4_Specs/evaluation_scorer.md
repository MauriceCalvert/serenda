# Spec: evaluation_scorer.py

**Responsibility:** Per-piece evaluation dashboard (v1_plan ruling 7).
Nothing fails on a score; the scorer exists so tuning shows its
effects batch-wide. Emitted into the `.trace` (`Scores:` block) by the
driver and tabulated per batch by `tools/compose_cli.py`
(`batch_summary.txt`).

**File:** `src/scorer/evaluation_scorer.py`
**Tests:** `tests/evaluation_scorer_test.py`

---

## Function: `score_piece`

```python
def score_piece(
    notes: list[Note],
    metre: tuple[int, int],
    home_key: str,
    hard_fault_count: int,
) -> PieceScores:
```

`PieceScores` fields:

| field | meaning |
|---|---|
| `hard_fault_count` | from the piece checker, passed through |
| `smoothness` | Huron pitch proximity: fraction of contiguous melodic moves <= 2 semitones, all voices pooled |
| `mean_interval_st` | mean absolute contiguous melodic interval, semitones |
| `harmonic_quality` | mean vertical quality over all attack offsets where two voices sound: imperfect consonances 1.0, perfect 0.7, dissonance 0.0 (`HARMONIC_QUALITY_BY_CLASS`), strong beats weighted x2 |
| `key_correlation` | Pearson correlation of the duration-weighted pitch-class distribution against the Krumhansl-Kessler profile of the home key |

Constants live in common/constants.py. Melodic intervals are measured
only across contiguous notes (rests break the line).

## Roadmap

Tension-arc conformance joins in v1.1 (needs the arc's per-bar targets
available at scoring time); Temperley expectation modelling is
post-v1 (ruling 7).
