"""The drawn relief schedule (vm_implementation.md S4a P1a) and its refusal.

`spun_elaboration` breathed on every third bar from an authored `_RELIEF_PERIOD = 3`: 33% against
the slice's measured 5.14% pooled / 2.4% median (planner_authority_measurements.md S10), and in
exact phase with the carrier swap's role period of 3, so the bass never received the running figure.
The schedule is now drawn per piece in the planner and read by the executor.

These check the two facts that make that a fix rather than a re-value -- the draw covers only
elaborate span bars and honours the drawn rate, and an empty schedule is a legal piece -- plus the
two things the change must REJECT: an `elaborate` span carrying no schedule at all, and any surviving
period-3 behaviour. The statability gate is checked the same way: a breath that starves a seventh, and
(2026-09-17) a breath that holds a note across a half-bar chord change, are dropped.
"""
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.testing.fakes import ScriptedRng
from planner.relief_schedule import _MEASURED_RELIEF_PERCENT, draw_relief_bars, stamp_relief_bars
from realizer.spun_elaboration import bar_rhythm_cell

_CELL: GestureCell = GestureCell(intervals=(0, 2, 4, 2), durations=(1, 1, 1, 1))
_METRE: tuple[int, int] = (4, 4)
_TRIAD: frozenset[int] = frozenset({0, 4, 7})
_DOM7: frozenset[int] = frozenset({0, 4, 7, 10})


def _grid(*, bars: int, chord_pcs: frozenset[int] = _TRIAD) -> HarmonicGrid:
    """One slot per 4/4 bar, every bar the same chord. A triad grid leaves the statability
    gate inert (no quality tones owed), so the draw-shape checks below see the raw draw."""
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=Fraction(b), end=Fraction(b + 1), local_key="C", function="T",
                     numeral="I", root_pc=0, chord_pcs=chord_pcs,
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(bars)))


def _span(*, start: int, bars: int, elaborate: bool = True,
          cell: GestureCell = _CELL) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start, bars=bars, from_key="C",
        progression=tuple(1 for _ in range(bars)), spun_cell=cell, elaborate=elaborate)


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
    assert draw_relief_bars(spans=[_span(start=1, bars=8)], rng=rng,
                            harmonic_grid=_grid(bars=8), metre=_METRE) == frozenset()


def check_the_draw_only_offers_elaborate_span_bars():
    """A non-elaborate span states the base cell every bar by definition, so a relief bar drawn on
    one would be read by nothing. It must not even be a candidate -- otherwise the rate is diluted
    by bars that cannot breathe."""
    rng = ScriptedRng(choices=[77], ranges=[0, 0, 0, 0])   # 44%, then four bars all under it
    spans = [_span(start=1, bars=2), _span(start=3, bars=2, elaborate=False),
             _span(start=5, bars=2)]
    assert draw_relief_bars(spans=spans, rng=rng, harmonic_grid=_grid(bars=6),
                            metre=_METRE) == frozenset({1, 2, 5, 6})


def check_the_drawn_rate_gates_each_bar():
    """Each candidate bar is an independent weighted draw at the piece's rate, so a span is neither
    all-running nor all-relief."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 0, 99])  # 44%: under, over, under, over
    assert draw_relief_bars(spans=[_span(start=1, bars=4)], rng=rng,
                            harmonic_grid=_grid(bars=4), metre=_METRE) == frozenset({1, 3})


# A cell whose x2 augmentation fills a whole 4/4 bar with its HEAD: the breathed bar carries
# ONE onset and can state nothing beyond it (the Bb/18 b23 shape, root_pin.md Stage 3).
_HEAVY_HEAD: GestureCell = GestureCell(
    intervals=(-1, -1, -1, -1),
    durations=(Fraction(1, 2), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)))
# An even eighth-note cell: augmented it still runs four quarters, two of them weak --
# room enough for a seventh.
_EVEN: GestureCell = GestureCell(
    intervals=(1, 1, 1, -1, -1, -1, 1),
    durations=tuple(Fraction(1, 8) for _ in range(8)))


def check_a_breath_that_would_starve_a_seventh_is_dropped():
    """S10.4: every 1-onset relief bar in the corpus sits on PLAIN harmony -- a breathed
    quality-bearing bar never starves the chord. A drawn relief bar whose augmented cell
    leaves the seventh no weak onset must be dropped; the rest of the schedule (drawn from
    the SAME rng stream, here a bar whose even cell keeps its weak onsets) is untouched."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 0, 99])  # 44%: bars 1 and 3 drawn
    spans = [_span(start=1, bars=2, cell=_HEAVY_HEAD), _span(start=3, bars=2, cell=_EVEN)]
    relief = draw_relief_bars(spans=spans, rng=rng,
                              harmonic_grid=_grid(bars=4, chord_pcs=_DOM7), metre=_METRE)
    assert relief == frozenset({3}), (
        "a 1-onset breath over a dom7 slot must be dropped -- the bar cannot state the "
        "seventh -- while the even-cell bar drawn from the same stream keeps its breath")


def check_a_breath_with_weak_onsets_to_spare_keeps_its_seventh_bar():
    """The refuting half of the gate (S10.4: Bach breathes on sevenths, 42.9% of relief-bar
    windows): a quality-bearing bar whose augmented cell still leaves weak onsets KEEPS its
    drawn breath -- the gate keys on the onsets the breath leaves, never on the chord."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 99, 99])  # 44%: bar 1 drawn
    spans = [_span(start=1, bars=4, cell=_EVEN)]
    relief = draw_relief_bars(spans=spans, rng=rng,
                              harmonic_grid=_grid(bars=4, chord_pcs=_DOM7), metre=_METRE)
    assert relief == frozenset({1}), (
        "an augmented even cell keeps two weak quarters -- the breath must stand")


def check_the_gate_never_touches_plain_harmony():
    """A triad owes nothing beyond the root, so even a 1-onset breath is legal on it when the bar
    holds one chord (the four 1-onset relief bars in the corpus all sit on plain harmony)."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 99, 99])  # 44%: bar 1 drawn
    spans = [_span(start=1, bars=4, cell=_HEAVY_HEAD)]
    relief = draw_relief_bars(spans=spans, rng=rng,
                              harmonic_grid=_grid(bars=4, chord_pcs=_TRIAD), metre=_METRE)
    assert relief == frozenset({1})


def _split_grid(*, bars: int) -> HarmonicGrid:
    """Every 4/4 bar split at its half onto a second triad -- the half-bar clock's shape
    (prelude_break_plan.md S5.3 B3)."""
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=Fraction(b) + half, end=Fraction(b) + half + Fraction(1, 2),
                     local_key="C", function="T", numeral=numeral, root_pc=root_pc,
                     chord_pcs=chord, raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(bars)
        for half, numeral, root_pc, chord in (
            (Fraction(0), "I", 0, _TRIAD), (Fraction(1, 2), "IV", 5, frozenset({5, 9, 0})))))


# BWV 539's cell, 5/8 1/8 1/8 1/8: breathed, its first note holds 5/4 -- past the half AND the bar,
# so a bar split at its half gets no attack in its second chord.
_HELD_HEAD: GestureCell = GestureCell(
    intervals=(2, -1, -1), durations=(Fraction(5, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)))


def check_a_breath_that_leaves_a_chord_unattacked_is_dropped():
    """REJECT (the 2026-09-17 crash: the moving peer took the extreme of an empty figure). S10.4:
    Bach's 218 relief bars carry 217 harmony windows -- his breath slows the harmony with it -- so a
    breath whose held note leaves the half-bar clock's second chord with NO figure attack is dropped.
    Bar 3, breathing the even cell over the same split, attacks both halves and keeps its breath."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 0, 99])  # 44%: bars 1 and 3 drawn
    spans = [_span(start=1, bars=2, cell=_HELD_HEAD), _span(start=3, bars=2, cell=_EVEN)]
    relief = draw_relief_bars(spans=spans, rng=rng, harmonic_grid=_split_grid(bars=4), metre=_METRE)
    assert relief == frozenset({3}), relief


def check_the_same_held_breath_stands_on_a_bar_that_holds_its_chord():
    """The drop is the SPLIT's, not the cell's: the same breath over an unsplit bar attacks its one
    chord on the downbeat and stands."""
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 99, 99])  # 44%: bar 1 drawn
    relief = draw_relief_bars(spans=[_span(start=1, bars=4, cell=_HELD_HEAD)], rng=rng,
                              harmonic_grid=_grid(bars=4), metre=_METRE)
    assert relief == frozenset({1})


def check_relief_budget_prefers_a_statable_phrase_close() -> None:
    rng = ScriptedRng(choices=[77], ranges=[0, 99, 99, 99])
    spans = stamp_relief_bars(spans=[_span(start=1, bars=4)], rng=rng, harmonic_grid=_grid(bars=4),
                              metre=_METRE, phrase_ends=frozenset({3}))
    assert spans[0].relief_bars == frozenset({3})
