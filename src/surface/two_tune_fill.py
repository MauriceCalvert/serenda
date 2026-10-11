"""The TWO-TUNE bar: one hand playing two interleaved tunes (docs/Tier3_Design/scarlatti_two_tunes.md S5.2), executed
from its plan (`common.domain_two_tune.TwoTuneBar`) -- planned, executed, never searched.

A topic's first bar SEATS the tunes from the bar's anchor (the chord tone `melody_fill` opens a bar on): a pair
sequence starts on the chord tone nearest the anchor from which the whole topic stays in the compass (the anchor
itself where none does -- `two_tune_pairs.next_pair` then turns the tunes round at the edge); a pedal holds the
planned scale degree nearest the anchor; the other rules start on the anchor. Every later pair moves by the rule
(`two_tune_pairs`). A pair sounds its beat note first: the upper tune when the plan says so. The bar is asserted to
be what S2.1 defines -- a zigzag, the tunes never crossing, never both standing still.
"""
from __future__ import annotations

from collections.abc import Sequence

from common.domain_two_tune import (TWO_TUNE_ARPEGGIO, TWO_TUNE_PAIR_SEQUENCE, TWO_TUNE_PEDAL, TWO_TUNE_TRIPLE,
                                    TwoTuneBar)
from surface.melody_chord_tones import _chord_tones_near
from surface.two_tune_pairs import PosMidi, Tunes, chord_tone, next_pair

_OCTAVE_STEPS: int = 7


def _fits(p: int, pos_midi: PosMidi, low: int, high: int) -> bool:
    return low <= pos_midi(p) <= high


def _seat_sequence(plan: TwoTuneBar, anchor: int, base: int, pos_midi: PosMidi, low: int, high: int,
                   pairs: int) -> int:
    """The pair sequence's first beat note: the chord tone nearest *anchor* from which all *pairs* stay in compass."""
    tones: list[int] = sorted(_chord_tones_near(base_pos=base, near=anchor), key=lambda p: (abs(p - anchor), p))
    fit: list[int] = [t for t in tones if all(
        _fits(t + k * plan.move, pos_midi, low, high) and _fits(t + k * plan.move + plan.cell, pos_midi, low, high)
        for k in range(pairs))]
    return fit[0] if fit else anchor


def seat(*, plan: TwoTuneBar, anchor: int, base: int, pos_midi: PosMidi, low: int, high: int, pairs: int) -> Tunes:
    """The tunes' first pair (module docstring)."""
    direction: int = 1 if plan.move > 0 else -1
    if plan.rule == TWO_TUNE_PAIR_SEQUENCE:
        beat: int = _seat_sequence(plan, anchor, base, pos_midi, low, high, pairs)
        return Tunes(upper=max(beat, beat + plan.cell), lower=min(beat, beat + plan.cell), beat=beat,
                     direction=direction)
    if plan.rule == TWO_TUNE_ARPEGGIO:
        other: int = chord_tone(base=base, near=anchor, direction=-1 if plan.upper_first else 1, count=plan.cell)
        return Tunes(upper=max(anchor, other), lower=min(anchor, other), beat=anchor, direction=direction)
    fixed: int = anchor
    if plan.rule == TWO_TUNE_PEDAL:
        fixed = min((p for p in range(anchor - _OCTAVE_STEPS, anchor + _OCTAVE_STEPS + 1)
                     if p % _OCTAVE_STEPS == plan.degree - 1  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
                     and _fits(p, pos_midi, low, high) and _fits(p + plan.cell, pos_midi, low, high)),
                    key=lambda p: (abs(p - anchor), p))
    return Tunes(upper=max(fixed, fixed + plan.cell), lower=min(fixed, fixed + plan.cell), beat=fixed,
                 direction=direction)


def _assert_two_tunes(line: Sequence[int]) -> None:
    steps: list[int] = [b - a for a, b in zip(line, line[1:])]
    assert all(s != 0 for s in steps) and all((a > 0) != (b > 0) for a, b in zip(steps, steps[1:])), (
        f"a two-tune bar must zigzag (the direction flips every note, never a repeat): {list(line)}")
    assert all((line[k + 2] > line[k + 1]) == (line[k] > line[k + 1]) for k in range(len(line) - 2)), (
        f"the two tunes cross: {list(line)}")


def in_line(*, plans: Sequence[TwoTuneBar | None], i: int, rhythm: Sequence[Sequence], keys: Sequence[str],
            anchor: int, at: Tunes | None, before: int | None, base: int, pos_midi: PosMidi, low: int, high: int,
            landing: bool) -> tuple[list[int], Tunes | None]:
    """`melody_fill.fill_line`'s two-tune bar *i* of the span (*plans*, *rhythm*, *keys* one per span bar): the topic
    may not hold the span's last bar (it walks to the cadence), and continues only within one local key."""
    plan: TwoTuneBar | None = plans[i]
    assert plan is not None and not landing, f"span bar {i}: a two-tune topic ends before the bar that lands the span"
    assert plan.start or (i > 0 and plans[i - 1] is not None and keys[i - 1] == keys[i]), (
        f"span bar {i}: a two-tune topic continues only from a two-tune bar in the same local key -- start it here")
    j: int = i + 1
    while j < len(plans) and plans[j] is not None and not plans[j].start:
        j += 1
    return two_tune_bar(plan=plan, notes=len(rhythm[i]), anchor=anchor, at=at, base=base, pos_midi=pos_midi, low=low,
                        high=high, pairs_left=sum(len(rhythm[k]) for k in range(i, j)) // 2, before=before)


def two_tune_bar(*, plan: TwoTuneBar, notes: int, anchor: int, at: Tunes | None, base: int, pos_midi: PosMidi,
                 low: int, high: int, pairs_left: int, before: int | None = None) -> tuple[list[int], Tunes | None]:
    """One bar of *notes* positions (and where the tunes end); *at* the tunes after the bar before (None: none),
    *pairs_left* the topic's pairs from this bar on, *before* the line's last position (asserting the zigzag across
    the bar line within a topic)."""
    if plan.rule == TWO_TUNE_TRIPLE:
        assert notes == 3, f"a triple is three notes, the bar holds {notes}"
        line: list[int] = [anchor, chord_tone(base=base, near=anchor + plan.cell - 1, direction=1, count=1), anchor - 1]
        _assert_two_tunes(line)
        return line, None
    assert notes % 2 == 0, f"a two-tune bar of pairs holds an even number of notes, got {notes}"  # lawcheck: L028 a note count's parity (pairs of notes), one unit
    out: list[int] = []
    tunes: Tunes | None = None if plan.start else at
    for _k in range(notes // 2):
        tunes = (seat(plan=plan, anchor=anchor, base=base, pos_midi=pos_midi, low=low, high=high, pairs=pairs_left)
                 if tunes is None else next_pair(plan=plan, at=tunes, base=base, pos_midi=pos_midi, low=low, high=high))
        out += [tunes.upper, tunes.lower] if plan.upper_first else [tunes.lower, tunes.upper]
    _assert_two_tunes(([before] if before is not None and not plan.start else []) + out)
    return out, tunes
