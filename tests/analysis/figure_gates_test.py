"""Falsifiable guards for the figure miner gates (figure_gates)."""
from __future__ import annotations

import collections

from analysis.device import figure_gates


def check_self_keep_ratio() -> None:
    assert figure_gates.self_keep(6, 10) == 0.6
    assert figure_gates.self_keep(0, 0) == 0.0                    # no cells -> 0, not a div error


def check_confusion_normalises() -> None:
    c = collections.Counter({"F.scale": 8, "F.arpeggio": 2})
    assert figure_gates.confusion(c) == {"F.scale": 80, "F.arpeggio": 20}
    assert figure_gates.confusion(collections.Counter()) == {}


def check_thresholds_are_fixed_a_priori() -> None:
    """The gate thresholds are constants set before results (E007: not tuned to pass)."""
    assert figure_gates.MIN_SELF_KEEP == 0.60
    assert figure_gates.MIN_CELLS == 8
