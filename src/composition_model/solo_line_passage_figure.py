"""A passage's FIGURE laid into a bar, and the line laid in TIME (`docs/Tier3_Design/violin_prelude.md` S11.4).

A figure is an explicit cycle -- one tuple of rank names per beat, a bar long (`SurfaceRules`) -- read slot by
slot, each slot sounding its rank's pitch this bar; never a modulus on a slot index (L028). A fall's ranks are
its voicing, (bass, inner, upper, top); a pin passage's its walker's note this bar, its pin and the other rank.

A line is laid in time by ACCUMULATION: every note lasts one grain from the onset the note before it ended on,
and every bar ends on its own bar line -- but the piece's last, whose last note is held to it (the final bar's
rise, S11.5).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.domain_frame import Passage
from common.domain_passage_rules import FALL_RANKS, PIN_RANKS, Cycle


def laid(*, cycle: Cycle, ranks: Mapping[str, int]) -> tuple[int, ...]:
    """One bar of `cycle`, each slot its rank's pitch."""
    return tuple(ranks[rank] for beat in cycle for rank in beat)


def fall_ranks(*, voicing: tuple[int, ...]) -> dict[str, int]:
    """A fall's ranks from its voicing (bass, inner, upper, top)."""
    return dict(zip(FALL_RANKS, voicing, strict=True))


def pin_ranks(*, passage: Passage, bar: int, other: int) -> dict[str, int]:
    """A pin passage's ranks at `bar`: its walker's note there, its pin, the other rank."""
    return dict(zip(PIN_RANKS, (passage.walker[bar - passage.first_bar], passage.pin, other), strict=True))


def timed(*, bars: Sequence[tuple[int, ...]], grain: Fraction,
          bar: Fraction) -> tuple[tuple[Fraction, Fraction, int], ...]:
    """(onset, duration, pitch) for every note of `bars`, from onset 0."""
    out: list[tuple[Fraction, Fraction, int]] = []
    onset = line = Fraction(0)
    for number, pitches in enumerate(bars, start=1):
        line += bar
        for pitch in pitches:
            out.append((onset, grain, pitch))
            onset += grain
        assert onset == line or (number == len(bars) and onset < line), (
            f"bar {number} of {len(bars)} lays {len(pitches)} notes of {grain} against a bar of {bar}: only the "
            f"last bar may end short of its bar line, its last note held to it")
    last_onset, _grain, last_pitch = out[-1]
    out[-1] = (last_onset, line - last_onset, last_pitch)
    return tuple(out)
