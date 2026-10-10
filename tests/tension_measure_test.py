"""The realised tension curve must be MEASURABLE, and must disagree with a plan it did not
realise (#0207 step 4).

The finding's acceptance names one fixture above all: a deliberately FLAT piece whose
measured curve must NOT match its planned one. That is
`check_a_flat_piece_does_not_match_an_arch_plan`, and it is what converts the dramaturgic
arc from falsifiable-but-inaudible into a measured gap with a number on it. Every other
check here exists to stop that one passing for the wrong reason -- a measurer that returned
a constant, or noise, would "disagree with the plan" just as loudly.

Synthetic notes throughout: no compose, no corpus, milliseconds. The point is the READER,
and a reader tested through a two-minute compose is a reader nobody runs.
"""
from __future__ import annotations

from fractions import Fraction

from common.curve import dtw_distance, resample
from common.domain import Note
from scorer.tension_measure import carriers, measure_tension

_BAR = Fraction(1)          # 4/4
_BARS = 16
_LOW, _HIGH = 60, 84
# Attacks per bar, rising with the climb. Each divides the tick grid (common.ticks): a seventh of a
# bar does not, and a Note refuses an onset off the grid.
_DENSITIES: tuple[int, ...] = (2, 3, 4, 5, 6, 8)


def _note(*, pitch: int, onset: Fraction, voice: int, duration: Fraction = Fraction(1, 4)) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _flat(*, bars: int = _BARS) -> list[Note]:
    """The same bar, `bars` times: same register, same density, same intervals. Whatever
    tension is, this piece has none of its shape."""
    out: list[Note] = []
    for bar in range(bars):
        for step in range(4):
            at = bar * _BAR + Fraction(step, 4)
            out.append(_note(pitch=_LOW + 12, onset=at, voice=0))
            out.append(_note(pitch=_LOW, onset=at, voice=1))
    return out


def _arching(*, bars: int = _BARS) -> list[Note]:
    """A piece that genuinely arches: the top line climbs to a peak two-thirds through and
    falls back, and the density rises with it."""
    out: list[Note] = []
    peak = int(bars * 2 / 3)
    for bar in range(bars):
        climb = bar / peak if bar <= peak else max(0.0, 1.0 - (bar - peak) / (bars - peak))
        top = _LOW + 12 + int((_HIGH - _LOW - 12) * climb)
        steps = _DENSITIES[int((len(_DENSITIES) - 1) * climb)]
        for step in range(steps):
            at = bar * _BAR + Fraction(step, steps)
            out.append(_note(pitch=top, onset=at, voice=0, duration=Fraction(1, steps)))
            out.append(_note(pitch=_LOW, onset=at, voice=1, duration=Fraction(1, steps)))
    return out


def _arch_plan(*, bars: int = _BARS, climax: float = 2 / 3) -> tuple[float, ...]:
    """A planned arc of the shape DramaturgicArc carries: rise to the climax, relax after."""
    out: list[float] = []
    for bar in range(bars):
        pos = bar / (bars - 1)
        out.append(pos / climax if pos <= climax
                   else 1.0 - 0.7 * (pos - climax) / (1.0 - climax))
    return tuple(out)


def _fit(curve: tuple[float, ...], plan: tuple[float, ...]) -> float:
    return dtw_distance(a=curve, b=resample(curve=plan, length=len(curve)))


def check_the_curve_has_one_value_per_bar_indexed_from_bar_one() -> None:
    """DramaturgicArc.tension_curve's own convention, so the two are comparable at all."""
    curve = measure_tension(notes=_arching(), bar_length=_BAR, total_bars=_BARS)
    assert len(curve) == _BARS, f"expected {_BARS} values, got {len(curve)}"
    assert all(0.0 <= v <= 1.0 for v in curve), curve


def check_a_flat_piece_does_not_match_an_arch_plan() -> None:
    """THE REJECT FIXTURE the finding names. A piece with no arc must not be reported as
    having realised one -- and it must fit the plan measurably WORSE than a piece that
    genuinely arches, or the measure is not discriminating, merely different."""
    plan = _arch_plan()
    flat_fit = _fit(measure_tension(notes=_flat(), bar_length=_BAR, total_bars=_BARS), plan)
    arch_fit = _fit(measure_tension(notes=_arching(), bar_length=_BAR, total_bars=_BARS), plan)
    assert arch_fit < flat_fit, (
        f"the arching piece fits the arch plan no better than the flat one "
        f"({arch_fit:.3f} vs {flat_fit:.3f}); this measure cannot tell them apart, so it "
        f"would report a flat piece as having realised its arc")


def check_the_flat_piece_measures_flat() -> None:
    """The other half: it is not enough that the flat piece MISSES the plan -- it must
    itself be flat. A measurer emitting noise would also miss the plan."""
    curve = measure_tension(notes=_flat(), bar_length=_BAR, total_bars=_BARS)
    assert max(curve) - min(curve) < 0.25, (
        f"a piece of identical bars measured a spread of {max(curve) - min(curve):.3f}; "
        f"the reader is responding to something that is not in the music")


def check_the_arching_piece_peaks_near_where_it_was_built_to() -> None:
    """The measure must locate the climax, not merely notice that one exists."""
    curve = measure_tension(notes=_arching(), bar_length=_BAR, total_bars=_BARS)
    peak_bar = max(range(len(curve)), key=lambda i: curve[i])
    built_at = int(_BARS * 2 / 3)
    assert abs(peak_bar - built_at) <= 3, (
        f"peak measured at bar {peak_bar + 1}, built at bar {built_at + 1}")


def check_every_carrier_is_read_and_none_is_constant_on_an_arching_piece() -> None:
    """A carrier that never varies contributes nothing and would silently drop out of the
    blend -- which is how a three-carrier measure quietly becomes a one-carrier one."""
    measured = carriers(notes=_arching(), bar_length=_BAR, total_bars=_BARS)
    for name in ("register", "density"):
        values = getattr(measured, name)
        assert max(values) > min(values), f"{name} is constant across an arching piece"


def check_the_measure_reads_the_notes_and_not_the_plan() -> None:
    """It takes no plan argument at all, so it CANNOT agree with one by construction. This
    pins that as a contract rather than a present-day accident."""
    from inspect import signature
    params = set(signature(measure_tension).parameters)
    assert params == {"notes", "bar_length", "total_bars"}, (
        f"measure_tension takes {sorted(params)}; a plan/grid/trace parameter would let the "
        f"measurement agree with the intent it exists to test")
