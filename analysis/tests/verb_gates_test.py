"""Falsifiable guards for the verb miner gates (verb_gates)."""
from __future__ import annotations

import collections

from analysis.device import verb_gates


def check_self_keep_ratio() -> None:
    assert verb_gates.self_keep(6, 10) == 0.6
    assert verb_gates.self_keep(0, 0) == 0.0                    # no cells -> 0, not a div error


def check_confusion_normalises() -> None:
    c = collections.Counter({"V.scale": 8, "V.arpeggio": 2})
    assert verb_gates.confusion(c) == {"V.scale": 80, "V.arpeggio": 20}
    assert verb_gates.confusion(collections.Counter()) == {}


def check_thresholds_are_fixed_a_priori() -> None:
    """The gate thresholds are constants set before results (E007: not tuned to pass)."""
    assert verb_gates.MIN_SELF_KEEP == 0.60
    assert verb_gates.MIN_CELLS == 8
