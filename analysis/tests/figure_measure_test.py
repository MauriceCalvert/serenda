"""Falsifiable guards for the figure-recipe measurements (figure_measure)."""
from __future__ import annotations

import collections

from analysis.device import figure_measure as vm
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


def _ot(midi: int, offset: float, dur: float) -> Tok:
    return Tok(midi=midi, deg="1", rhy_denom=16, dotted=False, chordtone=True, susp=False,
               flags="=", offset=offset, duration=dur)


def check_span_beats_measured_from_offsets() -> None:
    """A run from onset 0.0 to 1.0 whole notes spans 4 quarter-note beats (#0166)."""
    run = [_ot(60, 0.0, 0.25), _ot(62, 0.25, 0.25), _ot(64, 0.5, 0.25), _ot(65, 0.75, 0.25)]
    assert vm.span_beats([run]) == [4, 4]


def check_span_beats_skips_offsetless_txt_runs() -> None:
    """`.txt` Toks carry duration 0 (no offsets) -> span_beats yields nothing, not a bogus 0."""
    assert vm.span_beats([[_t(60), _t(62)]]) == []
