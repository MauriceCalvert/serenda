"""The fortspinnung Form -- falsifiable tests for the circle-of-fifths spun-cell grammar.

The model (design v2, fortspinnung_circle_of_fifths.md) deploys one SUBJECT-derived cell
through a fixed arch: HEAD (Vordersatz, I-IV-V-I) -> two carrier-swapped WHEEL spans
(descending fifths, tonic withheld as the terminal body bar) -> one terminal cadence.
Each check ships a fixture a mis-built arch, or the retired self-sizing tower, would fail.
"""
import pytest

from composition_model.fortspinnung import (
    _WHEEL_STATIONS, _phase_spans, _wheel_progression,
)
from driver import compose

_R = None


def _piece(seed: int = 1000, home_key: str = "C", bars: int = 32):
    return compose(
        brief_dict={"genre": "fortspinnung_form", "seed": seed, "home_key": home_key},
        output_dir=None, total_bars=bars, trace=False, humanise_profile=None,
    )


def _cached():
    global _R
    if _R is None:
        _R = _piece()
    return _R


def _phases(r):
    return sorted(r.plan.figurations, key=lambda f: f.start_bar)


# --- pure planner-geometry checks (fast, no compose) ------------------------

def check_wheel_progression_ends_on_the_dominant():
    """The wheel is phase-aligned so its LAST bar stands on the dominant (5) -- it delivers
    V to the cadence and never presents the tonic as the terminal body bar (no premature
    resolution / double cadence, design 4.1). Falsifiable: plan_figuration_progression pins
    the last bar to the TONIC (degree 1), the very thing this variant must avoid."""
    for n in range(_MIN_N, 20):
        prog = _wheel_progression(n)
        assert len(prog) == n, (n, prog)
        assert prog[-1] == 5, (n, prog)          # delivers the dominant
        assert prog[-1] != 1                      # never a terminal tonic


def check_wheel_walks_the_descending_fifths_stations():
    """Every wheel bar is one of the descending-fifths stations I IV vii iii vi ii V -- the
    circle of fifths, not an arbitrary progression. Falsifiable: a stepwise or tonic-anchored
    fill would carry degrees outside the wheel."""
    prog = _wheel_progression(14)
    assert set(prog) <= set(_WHEEL_STATIONS), prog
    assert set(prog) == set(_WHEEL_STATIONS), prog   # two full turns hit every station


def check_phase_budget_enforced():
    """A body too short for HEAD (4) + a real WHEEL (>= 4) is a hard error, not a silent
    squeeze of the wheel to nothing. Falsifiable: proves the budget assert bites (a 6-bar
    body leaves only 2 wheel bars)."""
    with pytest.raises(AssertionError, match="wheel"):
        _phase_spans(home_key="C", body_end=6)


# --- composed-piece checks (share one compose) ------------------------------

def check_fortspinnung_builds_head_then_wheel():
    """The body is HEAD -> WHEEL-A -> WHEEL-B: a spun_gesture statement HEAD then two
    THREADED wheel spans (design 4 -- the HEAD states the Vordersatz, the WHEEL spins the
    fort zone). Falsifiable: a single figuration span, a gap/overlap, or the retired
    all-spun_gesture body fails."""
    phases = _phases(_cached())
    assert [f.figure_family for f in phases] == [
        "spun_gesture", "spun_thread", "spun_thread",
    ], [f.figure_family for f in phases]
    for a, b in zip(phases, phases[1:]):
        assert b.start_bar == a.start_bar + a.bars, (a.start_bar, a.bars, b.start_bar)


def check_fortspinnung_head_is_the_vordersatz():
    """The HEAD span states the Vordersatz I-IV-V-I (design 3), founding the key -- NOT the
    prelude_arch I-ii-V-I. Falsifiable: any other head cell differs."""
    head = _phases(_cached())[0]
    assert head.progression == (1, 4, 5, 1), head.progression


def check_fortspinnung_wheel_carrier_swaps():
    """The two WHEEL spans TRADE the figure hand-to-hand -- soprano then bass (carrier-swap).
    Falsifiable: a non-trading body keeps both soprano."""
    wheel = _phases(_cached())[1:3]
    assert [f.lead_role for f in wheel] == ["soprano", "bass"], [f.lead_role for f in wheel]


def check_fortspinnung_wheel_withholds_the_terminal_tonic():
    """The concatenated WHEEL never ENDS on the tonic -- it ends on the dominant, so the one
    terminal cadence owns the V->I (D017, design 4.1). Falsifiable: the tower's forced-home
    wheel resolved to degree 1 mid/end-body."""
    wheel = _phases(_cached())[1:3]
    prog = tuple(wheel[0].progression) + tuple(wheel[1].progression)
    assert prog[-1] == 5, prog
    assert prog == _wheel_progression(len(prog)), prog


def check_fortspinnung_head_cell_and_wheel_spin_model():
    """The HEAD carries the KOPFMOTIV statement cell (spun_cell); both WHEEL spans carry the
    SAME fort-zone SPIN MODEL (spin_model), drawn from the subject's fortspinnung zone and
    DISTINCT from the head cell (design 4.1 -- the wheel spins the developmental zone, not
    the tiny head incipit). Falsifiable: a wheel that re-uses the head cell, or spans with
    no material, or per-span-varying models fail."""
    phases = _phases(_cached())
    head, wheel = phases[0], phases[1:]
    # HEAD: the kopfmotiv statement cell, no spin model.
    assert head.spun_cell is not None and head.spin_model is None, head
    assert head.spun_cell.intervals and (
        len(head.spun_cell.durations) == len(head.spun_cell.intervals) + 1)
    # WHEEL: one invariant spin model on both carrier spans, no head cell.
    models = [w.spin_model for w in wheel]
    assert all(m is not None for m in models) and all(w.spun_cell is None for w in wheel), wheel
    assert len({(m.intervals, m.durations) for m in models}) == 1, [m.intervals for m in models]
    model = models[0]
    assert model.intervals and len(model.durations) == len(model.intervals) + 1, model


def check_fortspinnung_composes_fault_clean():
    """0 hard-fault ERRORS across home keys -- including the HEAD->WHEEL and carrier-swap
    seams. Falsifiable: a bad seam throws parallel_perfect / out-of-range."""
    for key, seed in (("C", 1000), ("G", 1001), ("Am", 1002)):
        r = _piece(seed=seed, home_key=key)
        errors = [f for f in r.faults if f.severity == "error"]
        assert errors == [], f"{key}/{seed}: {[(f.kind, f.detail) for f in errors]}"


# The smallest body the phase-bank accepts: HEAD 4 + MIN_WHEEL 4.
_MIN_N: int = 4
