"""figure_memory_f1_row -- one F1 tally as the pilot probe PRINTED it, and the reproduction's comparison
(docs/Tier3_Design/figure_memory.md sec 2.1 F1 "A prior to reproduce").

`row_of` stages a `Tally` under `figure_memory_registration.F1_ROW_KEYS`' statistic names at the probe's own
precision (output/nvoice_parts/m1/understand/corpus_carry_probe.py:230-278): counts exact; shares and means at
two decimals; the running line's medians unrounded, as `statistics.median` returns them. A strand table also
stages the counts behind its shares. `mismatches` compares a row with a prior row statistic by statistic, over
the PRIOR's keys only (a staged row carries more than the probe printed), and names each difference.
"""
from __future__ import annotations

from collections import Counter
from statistics import median
from typing import Mapping, Sequence

from figure_memory_f1_pairs import CLASSES, PATTERNS, STEP, klass
from figure_memory_f1_texture import OVER_BASS
from figure_memory_f1_units import Tally

_ABSENT = "<absent>"
_DECIMALS = 2    # the probe printed every share and mean at two decimals (probe :234, :248, :260)


def strand_table(counts: Counter[str], table: str) -> dict[str, object]:
    """{n, a share per class, the counts behind them}; {n: 0} alone where nothing was read (probe :230-234)."""
    got = {c: counts[f"{table}:{c}"] for c in CLASSES}
    n = sum(got.values())
    return {"n": n, **{c: round(v / n, _DECIMALS) for c, v in got.items()}, "counts": got} if n else {"n": 0}


def _median(values: Sequence[float]) -> float | None:
    return median(values) if values else None


def _rounded(value: float | None) -> float | None:
    return None if value is None else round(value, _DECIMALS)


def row_of(t: Tally) -> dict[str, object]:
    """The statistics 1-9 of a tally, named and rounded as the probe printed them."""
    c, cm, bl, op = t.counts, t.lists["centre"], t.lists["barline"], t.lists["opening"]
    return {
        "bars": c["units"], "mean_struck_pitches": _rounded(c["card"] / c["units"] if c["units"] else None),
        "pairs": c["pairs"],
        "chord_change": c["chord_change"], "equal_cardinality": c["equal_card"], "voice_led": c["voice_led"],
        "voice_led_at_chord_change": c["voice_led_change"], "equal_cardinality_at_chord_change": c["equal_card_change"],
        "rank_strands": strand_table(c, "rank"), "rank_strands_chord_change": strand_table(c, "rank_change"),
        "rank_strands_b4": strand_table(c, "rank_b4"), "nearest_strands": strand_table(c, "near"),
        "nearest_strands_b4": strand_table(c, "near_b4"), "bass_strand": strand_table(c, "bass"),
        "upper_strands_voice_led": {"hit": c["upper_vl"], "n": c["equal_card"]},
        "common_pcs_kept": {"kept": c["kept"], "common": c["common"]},
        "common_pcs_kept_b4": {"kept": c["kept_b4"], "common": c["common_b4"]},
        "centre_move": {"median": _rounded(_median(cm)), "mean": _rounded(sum(cm) / len(cm) if cm else None),
                        "n": len(cm)},
        "opening_move_le2": {"hit": sum(1 for x in op if x <= STEP), "n": len(op)},
        "runner_literal_pairs": {"pairs": c["runner_pairs"], "two_or_more_bars_apart": c["runner_far"]},
        "pattern": {p: c[f"pattern:{p}"] for p in PATTERNS},
        "running_line": {"barline_le2": sum(1 for x in bl if x <= STEP),
                         "barline_ge8": sum(1 for x in bl if klass(x) == "large"),
                         "n": len(bl), "median_barline": _median(bl), "median_opening": _median(op),
                         "median_travel": _median(t.lists["travel"])},
        "opening_over_bass": {k: c[f"open:{k}"] for k in OVER_BASS},
        "literal_repeats": {"per_actuator_pairs": c["literal_pairs"], "merged_pairs": c["merged_pairs"]},
    }


def _flat(d: Mapping[str, object], at: str = "") -> dict[str, object]:
    out: dict[str, object] = {}
    for key, value in d.items():
        out.update(_flat(value, f"{at}{key}.") if isinstance(value, dict) else {f"{at}{key}": value})
    return out


def mismatches(row: Mapping[str, object], prior: Mapping[str, object]) -> list[str]:
    """Every statistic the prior states that the row does not equal, as 'name measured != expected'."""
    got = _flat(row)
    return [f"{k} {got.get(k, _ABSENT)!r} != {want!r}" for k, want in _flat(prior).items()
            if got.get(k, _ABSENT) != want]
