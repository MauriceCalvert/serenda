"""The drawn relief schedule (vm_implementation.md S4a P1a) and its refusal.

`spun_elaboration` breathed on every third bar from an authored `_RELIEF_PERIOD = 3`: 33% against
the slice's measured 5.14% pooled / 2.4% median (planner_authority_measurements.md S10), and in
exact phase with the carrier swap's role period of 3, so the bass never received the running figure.
The schedule is now drawn per piece in the planner and read by the executor.

These check the two facts that make that a fix rather than a re-value -- the draw covers only
elaborate span bars and honours the drawn rate, and an empty schedule is a legal piece -- plus the
two things the change must REJECT: an `elaborate` span carrying no schedule at all, and any surviving
period-3 behaviour.
"""
import pytest

from common.domain import FigurationSpec, GestureCell
from common.testing.fakes import ScriptedRng
from planner.relief_schedule import _MEASURED_RELIEF_PERCENT, draw_relief_bars
from realizer.spun_elaboration import bar_rhythm_cell

_CELL: GestureCell = GestureCell(intervals=(0, 2, 4, 2), durations=(1, 1, 1, 1))


def _span(*, start: int, bars: int, elaborate: bool = True) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start, bars=bars, from_key="C", lead_voice=0,
        progression=tuple(1 for _ in range(bars)), spun_cell=_CELL, elaborate=elaborate)


def check_population_is_the_measured_one_not_a_summary():
    """S10: 78 movements, 26 of them never relieving, a 44% tail. The SHAPE is the artefact --
    a pooled mean here would be the defect the measurement was taken to remove."""
    assert len(_MEASURED_RELIEF_PERCENT) == 78
    assert _MEASURED_RELIEF_PERCENT.count(0) == 26
    assert max(_MEASURED_RELIEF_PERCENT) == 44
    assert list(_MEASURED_RELIEF_PERCENT) == sorted(_MEASURED_RELIEF_PERCENT), (
        "the population is stated ascending so a reader can see its shape; `choice` is uniform "
        "over it either way")


def check_a_zero_rate_piece_never_breathes():
    """26 of 78 movements relieve NEVER. That must survive as a legal outcome, not be rounded up:
    the empty schedule is what the corpus most often does."""
    rng = ScriptedRng(choices=[0], ranges=[])          # index 0 of the population is a 0% rate
    assert draw_relief_bars(spans=[_span(start=1, bars=8)], rng=rng) == frozenset()


def check_the_draw_only_offers_elaborate_span_bars():
    """A non-elaborate span states the base cell every bar by definition, so a relief bar drawn on
    one would be read by nothing. It must not even be a candidate -- otherwise the rate is diluted
    by bars that cannot breathe."""
    rng = ScriptedRng(choices=[77], ranges=[0, 0, 0, 0])   # 44%, then four bars all under it
    spans = [_span(start=1, bars=2), _span(start=3, bars=2, elaborate=False),
             _span(start=5, bars=2)]
    assert draw_relief_bars(spans=spans, rng=rng) == frozenset({1, 2, 5, 6})


def check_the_drawn_rate_gates_each_bar():
    """Each candidate bar is an independent weighted draw at the piece's rate, so a span is neither
    all-running nor all-relief."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 0, 99])  # 44%: under, over, under, over
    assert draw_relief_bars(spans=[_span(start=1, bars=4)], rng=rng) == frozenset({1, 3})


def check_the_executor_reads_the_schedule_and_augments_exactly_those_bars():
    relief = frozenset({7})
    assert bar_rhythm_cell(cell=_CELL, bar=6, relief_bars=relief) == _CELL
    breathed = bar_rhythm_cell(cell=_CELL, bar=7, relief_bars=relief)
    assert breathed.intervals == _CELL.intervals, "relief scales durations, never the shape"
    assert breathed.durations == tuple(d * 2 for d in _CELL.durations)


def check_no_bar_breathes_on_a_period_when_the_schedule_is_empty():
    """THE REJECT FIXTURE FOR THE DEFECT ITSELF. Under `_RELIEF_PERIOD = 3` bars 3, 6, 9 ... were
    augmented whatever the plan said, which is what put the relief in lockstep with the carrier
    swap's role period of 3. With an empty schedule every one of them must run."""
    for bar in (3, 6, 9, 12, 15, 18, 21, 24, 27):
        assert bar_rhythm_cell(cell=_CELL, bar=bar, relief_bars=frozenset()) == _CELL, (
            f"bar {bar} breathed with nothing scheduled -- a period survives somewhere")


def check_an_elaborate_span_without_a_drawn_schedule_is_REJECTED():
    """An absent draw is a planner fault and is NOT the same fact as a piece that never breathes.
    Reading None as an empty set would hide a planner that forgot to draw -- the failure that
    stamped `local_key` at every renderer tail and crashed at engrave (#0179)."""
    with pytest.raises(AssertionError, match="no relief schedule"):
        bar_rhythm_cell(cell=_CELL, bar=3, relief_bars=None)
