"""Falsifiable guards for the figure miner gates (figure_gates)."""
from __future__ import annotations

import collections

from analysis.device import figure_gates


def check_confusion_normalises() -> None:
    c = collections.Counter({"F.scale": 8, "F.arpeggio": 2})
    assert figure_gates.confusion(c) == {"F.scale": 80, "F.arpeggio": 20}
    assert figure_gates.confusion(collections.Counter()) == {}


def check_self_keep_gate_is_gone() -> None:
    """The vacuous recall gate was removed (#0293): scoring classify against a classify-derived
    discovery is analytic (recall 1.0 by construction), so `self_keep`/`MIN_SELF_KEEP` no longer
    exist. Confusion is the honest gate that stays."""
    assert not hasattr(figure_gates, "self_keep"), "the circular recall gate must be gone"
    assert not hasattr(figure_gates, "MIN_SELF_KEEP"), "its a-priori floor must be gone too"
    assert hasattr(figure_gates, "confusion"), "the honest note-level gate stays"


def check_min_cells_is_fixed_a_priori() -> None:
    """The withholding threshold is a constant set before results (E007: not tuned to pass)."""
    assert figure_gates.MIN_CELLS == 8
