"""Falsifiable guards for the verb-recipe measurements (verb_measure)."""
from __future__ import annotations

import collections

from analysis.device import verb_measure as vm
from analysis.device.decorated_read import Tok


def _t(midi: int, rhy: int = 16) -> Tok:
    return Tok(midi=midi, deg="1", rhy_denom=rhy, dotted=False, chordtone=True, susp=False, flags="=")


def check_pct_sums_to_exactly_100() -> None:
    assert sum(vm.pct(collections.Counter({16: 70, 8: 20, 32: 10})).values()) == 100
    assert sum(vm.pct(collections.Counter({1: 1, 2: 1, 3: 1})).values()) == 100   # largest-remainder
    assert vm.pct(collections.Counter()) == {}


def check_currency_counts_denoms() -> None:
    runs = [[_t(60, 16), _t(62, 16), _t(64, 8)]]
    assert vm.currency(runs) == collections.Counter({16: 2, 8: 1})


def check_contour_detects_arch_vs_monotone() -> None:
    assert vm.contours([[_t(60), _t(62), _t(64)]])["up"] == 1
    assert vm.contours([[_t(60), _t(67), _t(60)]])["arch"] == 1        # interior peak


def check_band_is_p25_p75_of_run_lengths() -> None:
    runs = [[_t(60)] * n for n in (2, 3, 4, 5)]
    assert vm.band(runs) == [3, 5]
    assert vm.band([]) == []
