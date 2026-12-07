"""The TWO-TUNE bar: one hand playing two interleaved tunes (docs/Tier3_Design/scarlatti_two_tunes.md S5.2), executed
from its plan (`common.domain_two_tune.TwoTuneBar`) -- planned, executed, never searched.

A topic's first bar SEATS the tunes from the bar's anchor (the chord tone `melody_fill` opens a bar on): a pair
sequence starts on the chord tone nearest the anchor from which the whole topic stays in the compass (the anchor
itself where none does -- `two_tune_pairs.next_pair` then turns the tunes round at the edge); a pedal holds the
planned scale degree nearest the anchor where the opening chord holds it, else the chord tone nearest the anchor (his
held note is a chord tone where his pedal starts, 73 of 88). The note that sounds
first is a chord tone, as on every later downbeat (`two_tune_pairs.next_pair`'s accent): the gait bass has no consonant
chord tone under a non-chord downbeat (T3's fourth compose: Am/2 and Dm/4 died at a pedal's first note). A chord
stepping starts on the anchor, or where its first pair would leave the compass or have no pair to move on to, on the
nearest chord tone from which it has (#528). Every later pair moves by the rule
(`two_tune_pairs`). A pair sounds its beat note first: the upper tune when the plan says so. The bar is asserted to
be what S2.1 defines -- a zigzag, the tunes never crossing, never both standing still.
"""
from __future__ import annotations

from collections.abc import Sequence

from common.domain_two_tune import (TWO_TUNE_ARPEGGIO, TWO_TUNE_PAIR_SEQUENCE, TWO_TUNE_PEDAL, TWO_TUNE_TRIPLE,
                                    TwoTuneBar)
from surface.melody_chord_tones import _chord_tones_near
from surface.two_tune_pairs import (_MIN_SPACING, PosMidi, Tunes, chord_tone, continues, next_pair, on_chord,
                                    partner)

_OCTAVE_STEPS: int = 7


def _fits(p: int, pos_midi: PosMidi, low: int, high: int) -> bool:
    return low <= pos_midi(p) <= high


def _seat_moving_pair(*, plan: TwoTuneBar, anchor: int, base: int, pos_midi: PosMidi, low: int, high: int,
                      pairs: int, direction: int) -> Tunes:
    """Admit the actual first pair before choosing a starting note."""
    starts = sorted(_chord_tones_near(base_pos=base, near=anchor), key=lambda pitch: (abs(pitch - anchor), pitch))
    seats: list[tuple[bool, Tunes]] = []
    for start in starts:
        if plan.rule == TWO_TUNE_PAIR_SEQUENCE:
            other = partner(base=base, beat=start, cell=plan.cell, move=plan.move)
            straight = all(_fits(start + k * plan.move, pos_midi, low, high)
                           and _fits(start + k * plan.move + plan.cell, pos_midi, low, high) for k in range(pairs))
        else:
            other = chord_tone(base=base, near=start, direction=-1 if plan.upper_first else 1, count=plan.cell)
            straight = True
        if _fits(start, pos_midi, low, high) and _fits(other, pos_midi, low, high):
            seats.append((not straight, Tunes(upper=max(start, other), lower=min(start, other),
                                             beat=start, direction=direction)))
    assert seats, f"The opening {plan.rule} pair cannot fit inside MIDI [{low}, {high}]."
    return min(seats, key=lambda item: item[0])[1]


def seat(*, plan: TwoTuneBar, anchor: int, base: int, pos_midi: PosMidi, low: int, high: int, pairs: int) -> Tunes:
    """The tunes' first pair (module docstring)."""
    direction: int = 1 if plan.move > 0 else -1
    if plan.rule in (TWO_TUNE_PAIR_SEQUENCE, TWO_TUNE_ARPEGGIO):
        return _seat_moving_pair(plan=plan, anchor=anchor, base=base, pos_midi=pos_midi, low=low, high=high,
                                 pairs=pairs, direction=direction)
    if plan.rule == TWO_TUNE_PEDAL:
        # The moving tune must have ROOM TO MOVE: on its side of the held tune, THREE places from the nearest the
        # spacing allows. Every downbeat snaps the moving tune to a chord tone (`next_pair`'s accent), and three
        # consecutive scale steps always hold a triad tone (its steps are 2, 2, 3); two need not. With less, a later
        # bar's chord can leave the moving tune no chord tone between the spacing and the compass edge, and
        # `next_pair` refuses (measured on essercizio Gm/16 with the band's top lowered a semitone: held 40, the
        # moving tune's room 42-43 on the band's top, neither a tone of the next bar's chord).
        side: int = 1 if plan.cell > 0 else -1
        near: list[int] = [p for p in _chord_tones_near(base_pos=base, near=anchor)
                           if abs(p - anchor) <= _OCTAVE_STEPS and _fits(p, pos_midi, low, high)
                           and _fits(p + plan.cell, pos_midi, low, high)
                           and _fits(p + side * (_MIN_SPACING + 2), pos_midi, low, high)]
        assert near, f"no chord tone within an octave of {anchor} holds a pedal in [{low}, {high}] -- a planner fault"
        fixed: int = min(near, key=lambda p: (p % _OCTAVE_STEPS != plan.degree - 1,  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
                                         abs(p - anchor), p))
        return _held_pair(plan=plan, fixed=fixed, base=base, direction=direction)
    # A chord stepping starts on the anchor where its pair sits in the compass with a pair to move on to (the
    # executor's own test, `two_tune_pairs.continues`), else on the chord tone nearest the anchor, within an octave,
    # that does (#528: essercizio Gm/51 seated the moving tune five steps over an anchor near the band's top, MIDI 93
    # over an 89 ceiling, and `next_pair` refused).
    tones: list[int] = [anchor] + sorted((p for p in _chord_tones_near(base_pos=base, near=anchor)
                                          if p != anchor and abs(p - anchor) <= _OCTAVE_STEPS),
                                         key=lambda p: (abs(p - anchor), p))
    pairs_from: list[Tunes] = [_held_pair(plan=plan, fixed=p, base=base, direction=direction) for p in tones]
    seats: list[Tunes] = [t for t in pairs_from
                          if continues(plan=plan, at=t, base=base, pos_midi=pos_midi, low=low, high=high)]
    assert seats, f"no chord tone within an octave of {anchor} seats a {plan.rule} in [{low}, {high}] -- a planner fault"
    return seats[0]


def _held_pair(*, plan: TwoTuneBar, fixed: int, base: int, direction: int) -> Tunes:
    """The first pair over the FIXED tune at *fixed*: the moving tune *plan.cell* steps from it, snapped to a chord
    tone where it sounds first (it takes the downbeat)."""
    moving: int = fixed + plan.cell
    if plan.upper_first != (plan.cell < 0):          # the moving tune sounds first: it takes the downbeat
        moving = on_chord(base=base, p=moving, snap=1 if plan.cell > 0 else -1)
    return Tunes(upper=max(fixed, moving), lower=min(fixed, moving), beat=fixed, direction=direction)


def _two_tunes(line: Sequence[int]) -> bool:
    """Whether *line* zigzags (the direction flips every note, never a repeat) and its two tunes never cross."""
    steps: list[int] = [b - a for a, b in zip(line, line[1:])]
    return (all(s != 0 for s in steps) and all((a > 0) != (b > 0) for a, b in zip(steps, steps[1:]))
            and all((line[k + 2] > line[k + 1]) == (line[k] > line[k + 1]) for k in range(len(line) - 2)))


def _assert_two_tunes(line: Sequence[int]) -> None:
    assert _two_tunes(line), f"a two-tune bar must zigzag, its tunes never crossing, never a repeat: {list(line)}"


# A restated figure's further moves, nearest first, and the octave moves that bring it back into the compass.
_FURTHER: tuple[int, ...] = (0, 1, -1, 2, -2, 3, -3)
_OCTAVES: tuple[int, ...] = (0, -7, 7)


def _restated(*, figure: Sequence[int], shift: int, base: int, pos_midi: PosMidi, low: int, high: int,
              before: int) -> list[int]:
    """The bar before's FIGURE moved by *shift* steps -- whole, so its shape is heard again (S5.2, restatement) --
    and, where its first note would be no chord tone (the downbeat) or it would leave the compass, moved on by the
    smallest further step that keeps both (in its own octave first, then an octave back toward the compass). A
    restatement starts its figure AGAIN: the zigzag runs within each statement, not across the seam (K33 b1-3: A4 to
    D5 to F#5 at each seam), which only never repeats the note before. A planned move never sounds as a literal
    repeat."""
    moves: list[list[int]] = [[p + shift + further + octave for p in figure]
                              for octave in _OCTAVES for further in _FURTHER]
    fit: list[list[int]] = [line for line in moves
                            if not (line == list(figure) and shift != 0) and line[0] != before
                            and line[0] in _chord_tones_near(base_pos=base, near=line[0])
                            and all(low <= pos_midi(p) <= high for p in line) and _two_tunes(line)]
    assert fit, (f"the figure {list(figure)} moved {shift} steps finds no chord-tone downbeat in [{low}, {high}] "
                 f"that does not repeat the note before -- a planner fault")
    return fit[0]


def topic_bars(*, plans: Sequence[TwoTuneBar | None], i: int) -> range:
    """The span bars of the two-tune topic that holds bar *i*: back to the bar that starts it, on to the bar before the
    next start or the first bar with no topic. A topic keeps ONE band, the lowest of its bars' ceilings
    (`melody_fill.fill_line`), so the room its seat reserves (`seat`) is still there in its last bar."""
    lo: int = i
    while lo > 0 and not plans[lo].start and plans[lo - 1] is not None:
        lo -= 1
    hi: int = i + 1
    while hi < len(plans) and plans[hi] is not None and not plans[hi].start:
        hi += 1
    return range(lo, hi)


def in_line(*, plans: Sequence[TwoTuneBar | None], i: int, rhythm: Sequence[Sequence], keys: Sequence[str],
            anchor: int, at: Tunes | None, before: int | None, base: int, pos_midi: PosMidi, low: int, high: int,
            landing: bool, figure: Sequence[int] | None = None) -> tuple[list[int], Tunes | None]:
    """`melody_fill.fill_line`'s two-tune bar *i* of the span (*plans*, *rhythm*, *keys* one per span bar): the topic
    may not hold the span's last bar (it walks to the cadence), and continues only within one local key."""
    plan: TwoTuneBar | None = plans[i]
    assert plan is not None and not landing, f"span bar {i}: a two-tune topic ends before the bar that lands the span"
    assert plan.start or (i > 0 and plans[i - 1] is not None and (plan.restate is not None or keys[i - 1] == keys[i])), (
        f"span bar {i}: a two-tune topic continues only from a two-tune bar, in the same local key unless it restates "
        f"the figure (a restatement in the next key is a sequence) -- start it here")
    j: int = topic_bars(plans=plans, i=i).stop
    return two_tune_bar(plan=plan, notes=len(rhythm[i]), anchor=anchor, at=at, base=base, pos_midi=pos_midi, low=low,
                        high=high, pairs_left=sum(len(rhythm[k]) for k in range(i, j)) // 2, before=before,
                        figure=figure)


def two_tune_bar(*, plan: TwoTuneBar, notes: int, anchor: int, at: Tunes | None, base: int, pos_midi: PosMidi,
                 low: int, high: int, pairs_left: int, before: int | None = None,
                 figure: Sequence[int] | None = None) -> tuple[list[int], Tunes | None]:
    """One bar of *notes* positions (and where the tunes end); *at* the tunes after the bar before (None: none),
    *pairs_left* the topic's pairs from this bar on, *before* the line's last position (asserting the zigzag across
    the bar line within a topic), *figure* the bar before's positions (the figure a restating bar moves)."""
    if plan.restate is not None:
        assert figure is not None and before is not None and len(figure) == notes, (
            f"a restating bar needs the bar before's figure of {notes} notes, got {figure}")
        return _restated(figure=figure, shift=plan.restate, base=base, pos_midi=pos_midi, low=low, high=high,
                         before=before), at
    if plan.rule == TWO_TUNE_TRIPLE:
        assert notes == 3, f"a triple is three notes, the bar holds {notes}"
        line: list[int] = [anchor, chord_tone(base=base, near=anchor + plan.cell - 1, direction=1, count=1), anchor - 1]
        _assert_two_tunes(line)
        return line, None
    assert notes % 2 == 0, f"a two-tune bar of pairs holds an even number of notes, got {notes}"  # lawcheck: L028 a note count's parity (pairs of notes), one unit
    out: list[int] = []
    tunes: Tunes | None = None if plan.start else at
    for k in range(notes // 2):
        tunes = (seat(plan=plan, anchor=anchor, base=base, pos_midi=pos_midi, low=low, high=high, pairs=pairs_left)
                 if tunes is None else next_pair(plan=plan, at=tunes, base=base, pos_midi=pos_midi, low=low, high=high,
                                                 accent=k == 0))
        out += [tunes.upper, tunes.lower] if plan.upper_first else [tunes.lower, tunes.upper]
    _assert_two_tunes(([before] if before is not None and not plan.start else []) + out)
    return out, tunes
