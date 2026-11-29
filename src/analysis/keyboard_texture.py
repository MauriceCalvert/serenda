"""The right hand's FIGURE, bar by bar: how often a bar restates the bar before, by how much, and in what rhythm
(scarlatti_genre.md S2.7).

A movement is given as its upper line -- the top note of each onset of its upper staff -- grouped by notated bar:
`{bar: ((offset_in_bar, midi), ...)}`, offsets in whole-note units from the bar line. Each bar is compared with the
bar before. It RESTATES it when the two have the same onsets and

- the same pitches (`exact`),
- the same intervals (`transposed`),
- intervals within a semitone and the same direction (`diatonic`: a sequence in the scale), or
- the same directions alone (`contour`);

a bar with the same onsets and none of these is `rhythm`, any other `new`. A bar of one onset holds and is not
compared. The shift of a restatement is its first pitch's move, in diatonic steps. Pure: the reader
(`tools/research/mine_keyboard_texture.py`) owns the database; `analysis.keyboard_texture_table` folds a metre's
movements into the `figure_plan.yaml` table `planner.figure_plan_load` reads.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_form import FIGURE_RESTATED_TIERS

Figure = tuple[tuple[Fraction, int], ...]

RESTATED: tuple[str, ...] = FIGURE_RESTATED_TIERS
_SEMITONES_PER_OCTAVE: int = 12
_STEPS_PER_OCTAVE: int = 7


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def classify(*, prev: Figure, cur: Figure) -> str:
    """The tier of *cur* against *prev* (module docstring); both carry two or more onsets."""
    assert len(prev) >= 2 and len(cur) >= 2, "a held bar (one onset) is not compared"
    if [o for o, _ in prev] != [o for o, _ in cur]:
        return "new"
    pp: list[int] = [m for _, m in prev]
    pc: list[int] = [m for _, m in cur]
    if pp == pc:
        return "exact"
    ip: list[int] = [b - a for a, b in zip(pp, pp[1:])]
    ic: list[int] = [b - a for a, b in zip(pc, pc[1:])]
    if ip == ic:
        return "transposed"
    if all(abs(x - y) <= 1 and _sign(x) == _sign(y) for x, y in zip(ip, ic)):
        return "diatonic"
    if all(_sign(x) == _sign(y) for x, y in zip(ip, ic)):
        return "contour"
    return "rhythm"


def diatonic_shift(*, semitones: int) -> int:
    """A pitch move in semitones as the nearest number of diatonic steps (a third of either size is two)."""
    return _sign(semitones) * round(abs(semitones) * _STEPS_PER_OCTAVE / _SEMITONES_PER_OCTAVE)


def bar_cell(*, figure: Figure, bar_length: Fraction) -> tuple[Fraction, ...] | None:
    """The bar's rhythm as durations (each onset to the next, the last to the bar line), or None when the bar does not
    open on its downbeat or a duration is not dyadic (a tuplet: the notation grid is dyadic)."""
    if not figure or figure[0][0] != 0:
        return None
    onsets: list[Fraction] = [o for o, _ in figure]
    cell: tuple[Fraction, ...] = tuple(b - a for a, b in zip(onsets, [*onsets[1:], bar_length]))
    dyadic: bool = all(d > 0 and d.denominator & (d.denominator - 1) == 0 for d in cell)
    return cell if dyadic else None


def signature(figure: Figure) -> tuple[tuple[Fraction, ...], tuple[int, ...]]:
    """A figure's rhythm and contour: what makes two bars the same figure wherever they sit."""
    pitches: list[int] = [m for _, m in figure]
    return tuple(o for o, _ in figure), tuple(_sign(b - a) for a, b in zip(pitches, pitches[1:]))
