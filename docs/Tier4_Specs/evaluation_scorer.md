# Spec: evaluation_scorer.py

**Responsibility:** Per-piece evaluation dashboard (v1_plan ruling 7).
Nothing fails on a score; the scorer exists so tuning shows its
effects batch-wide. Emitted into the `.trace` (`Scores:` block) by the
driver and tabulated per batch by `tools/compose.py`
(`batch_summary.txt`).

**Files:** `src/scorer/evaluation_scorer.py` (`PieceScores`, `score_piece`,
`_tension_conformance`), with the measures split into siblings under the
M008 size cap: `evaluation_scorer_smoothness.py` (`_smoothness`,
`_smoothness_by_voice`, `_mean_interval`), `evaluation_scorer_harmonic.py`
(`_harmonic_quality`), `evaluation_scorer_key.py` (`_key_correlation`) and
`tension_measure.py` (`measure_tension`, the realised tension curve).
**Tests:** `tests/evaluation_scorer_test.py`

---

## Function: `score_piece`

```python
def score_piece(
    notes: list[Note],
    metre: tuple[int, int],
    home_key: str,
    hard_fault_count: int,
    *,
    tension_plan: tuple[float, ...],
) -> PieceScores:
```

`tension_plan` is the planned arc's per-bar tension curve (the driver
passes `tuple(plan.arc.tension_curve)`); an empty tuple means no arc.
Asserts a non-empty note list.

`PieceScores` fields:

| field | meaning |
|---|---|
| `hard_fault_count` | from the piece checker, passed through |
| `smoothness` | Huron pitch proximity: fraction of contiguous melodic moves <= 2 semitones, all voices pooled |
| `smoothness_by_voice` | the same census per voice (OD-2 target); emitted as `smoothness_v0`, `smoothness_v1`, ... |
| `mean_interval_st` | mean absolute contiguous melodic interval, semitones |
| `harmonic_quality` | mean vertical quality over all attack offsets where two voices sound: imperfect consonances 1.0, perfect 0.7, dissonance 0.0 (`HARMONIC_QUALITY_BY_CLASS`), strong beats weighted x2 |
| `key_correlation` | Pearson correlation of the duration-weighted pitch-class distribution against the Krumhansl-Kessler profile of the home key |
| `tension_dtw` | tension-arc conformance (#0207): DTW shape distance between the tension the notes realise (`measure_tension`) and the planned arc resampled to the realised bar count and peak-normalised; lower is closer. `None` when `tension_plan` is empty, and then omitted from `as_dict` |

`PieceScores.as_dict()` returns the flat `name -> float` map the tracer's
`Scores:` block prints.

`HARMONIC_QUALITY_BY_CLASS` lives in `src/common/constants_cadence.py`
(re-exported through `common.constants`). Melodic intervals are measured
only across contiguous notes (rests break the line).

## Roadmap

Temperley expectation modelling is post-v1 (ruling 7). Tension-arc
conformance, once on this roadmap for v1.1, is built (`tension_dtw` above).
