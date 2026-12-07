"""#528 -- the scarlatti (essercizio) seeds beyond the four: each cause the 2026-12-06 screens found, bound where it
arises, with the fixture its rule must reject.

1. The moving bass is hard on the checker's `literal_repeat` (`gait.gait_bass_priced.priced_line`'s refusal,
   `surface.surface_beat_bass_loops.loop_refusal`), the stream continued into the stamp after the span.
2. A bar of the head-derived line opens on a chord tone IN its compass (`surface.melody_fill._reached_anchor`).
3. An interior cadence formula keeps inside the instrument (`planner.cadence_formula.formula_in_compass`).
4. A chord-stepping two-tune topic is seated in its compass with a pair to move on to (`surface.two_tune_fill.seat`).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import Note
from common.domain_two_tune import TwoTuneBar
from gait.gait_bass import GaitBassBeat, _gait_bass_line
from gait.gait_bass_priced import priced_line
from planner.cadence_formula import formula_in_compass, seat_formula
from planner.entry_planner_octaves import _degree_octave_midi
from register.skeleton import key_pos_midi
from surface.melody_fill import _reached_anchor
from surface.surface_beat_bass_loops import loop_refusal, sounding_notes
from surface.two_tune_fill import _held_pair, seat
from surface.two_tune_pairs import next_pair

_C = key_pos_midi(key="C")
_E: Fraction = Fraction(1, 8)
_METRE: tuple[int, int] = (3, 8)
_BAR: Fraction = Fraction(3, 8)
_ROOT: dict[str, int] = {"I": 21, "IV": 24, "V": 25}   # C3 = position 21


def _span(chords: tuple[str, ...], mels: tuple[int, ...], start: Fraction = Fraction(0)) -> list[GaitBassBeat]:
    """One moving-bass beat per 8th under the lead *mels* (as `gait_bass_priced_test`)."""
    return [GaitBassBeat(onset=start + k * _E, duration=_E, prev_mel_midi=mels[k - 1] if k else None, mel_midi=m,
                         bass_base_pos=_ROOT[c], target_midi=48, inst_low=36, inst_high=65, seam_mel_midi=None,
                         pos_midi=_C, require_root=False, prefer_motion=True, downbeat=k % 3 == 0)
            for k, (c, m) in enumerate(zip(chords, mels))]


def _loops(line: list[int], beats: list[GaitBassBeat], refuse) -> bool:
    """Whether any prefix of *line* is refused."""
    return any(refuse(line[:k]) for k in range(1, len(line) + 1))


# --- 1. the bass's literal loop ------------------------------------------------------------------------------------

_HELD = _span(("I",) * 12, (72, 76, 79) * 4)             # one chord, four bars of 8ths: the sweep loops its triad


def check_a_line_that_loops_a_cell_three_times_is_refused() -> None:
    """MUST REJECT: under one chord held four bars today's line sweeps its three tones, a 3-event cell 3x (the
    checker's literal_repeat, an ERROR); the refusal fires on the note that completes the third copy, not before."""
    today: list[int] = _gait_bass_line(beats=_HELD)
    refuse = loop_refusal(beats=_HELD, context=[], after=[], voice=1, metre=_METRE, bar_length=_BAR)
    sounded: list[int] = [_C(p) for p in today]
    assert sounded[1:4] * 3 == sounded[1:10], f"the fixture must loop today: {sounded}"
    assert not any(refuse(today[:k]) for k in range(1, 10)) and refuse(today[:10])


def check_the_refused_line_is_the_next_best_legal_one() -> None:
    """With the refusal the priced line is complete, legal, unrefused, and today's line up to the note it changes."""
    refuse = loop_refusal(beats=_HELD, context=[], after=[], voice=1, metre=_METRE, bar_length=_BAR)
    today: list[int] = _gait_bass_line(beats=_HELD)
    line: list[int] | None = priced_line(beats=_HELD, price=lambda k, s, p: 0, refuse=refuse)
    assert line is not None and len(line) == len(_HELD) and not _loops(line, _HELD, refuse)
    first: int = next(k for k, (a, b) in enumerate(zip(line, today)) if a != b)
    assert line[:first] == today[:first] and first >= 6


def check_no_refusal_returns_today_s_line_and_a_total_refusal_returns_none() -> None:
    """A refusal of every complete line makes the exact walk enumerate them all (`gait_bass_priced`'s documented worst
    case), so the total refusal is shown on a three-beat span."""
    assert priced_line(beats=_HELD, price=lambda k, s, p: 0, refuse=lambda line: False) == _gait_bass_line(beats=_HELD)
    short: list[GaitBassBeat] = _HELD[:3]
    assert priced_line(beats=short, price=lambda k, s, p: 0, refuse=lambda line: len(line) == len(short)) is None


def check_the_loop_refusal_backtracks_a_note_not_the_span() -> None:
    """The walk's cost under the loop refusal: one refused prefix per completed copy it breaks, not an enumeration
    (24 beats of one chord: two refusals, 26 prefixes read)."""
    beats = _span(("I",) * 24, (72, 76, 79) * 8)
    base = loop_refusal(beats=beats, context=[], after=[], voice=1, metre=_METRE, bar_length=_BAR)
    calls: list[int] = []
    line = priced_line(beats=beats, price=lambda k, s, p: 0, refuse=lambda pre: calls.append(len(pre)) or base(pre))
    assert line is not None and len(calls) <= 2 * len(beats)


def check_the_loop_reads_the_bass_before_and_the_stamp_after() -> None:
    """MUST REJECT across the seams (C/14: one-bar spans between identical stamps): two copies already sounded before
    the span, and a span whose line repeats the cell is refused once the stamp after it completes the third copy."""
    beats = _span(("I", "I"), (72, 76), start=2 * _BAR)
    line: list[int] = _gait_bass_line(beats=beats)
    cell: list[Note] = sounding_notes(beats=beats, line=line, voice=1)
    held = Note(pitch=53, onset=0, duration=_E, voice=1, degree=1)       # the stamp's one held note, each copy
    copy = lambda at: [replace(n, onset=n.onset - 2 * _BAR + at) for n in cell] + [  # noqa: E731
        replace(held, onset=at + 2 * _E)]
    before: list[Note] = copy(Fraction(0)) + copy(_BAR)
    after: list[Note] = [replace(held, onset=2 * _BAR + 2 * _E)]
    beats = [replace(b, duration=_E) for b in beats]
    blind = loop_refusal(beats=beats, context=before, after=[], voice=1, metre=_METRE, bar_length=_BAR)
    seeing = loop_refusal(beats=beats, context=before, after=after, voice=1, metre=_METRE, bar_length=_BAR)
    assert not _loops(line, beats, blind) and _loops(line, beats, seeing)


# --- 2. the bar's opening chord tone -------------------------------------------------------------------------------

def check_a_bar_opens_in_its_compass() -> None:
    """MUST REJECT G/4 bar 101: over V in G a goal at G6 sits nearest F#6 (90), a semitone over the band's F6 (89);
    the bar opens on the nearest chord tone inside the band instead."""
    pm = key_pos_midi(key="G")
    goal: int = next(p for p in range(80) if pm(p) == 91)
    base: int = next(p for p in range(80) if pm(p) == 74)                 # D5: the V chord's root, seated
    frame = SimpleNamespace(mel_low=53, mel_high=89)
    anchor: int = _reached_anchor(goal_pos=goal, base_pos=base, pos_midi=pm, last_midi=86, frame=frame)
    assert pm(anchor) <= 89 and pm(anchor) % 12 in {2, 6, 9}
    loose = SimpleNamespace(mel_low=53, mel_high=96)
    assert pm(_reached_anchor(goal_pos=goal, base_pos=base, pos_midi=pm, last_midi=86, frame=loose)) == 90


# --- 3. the cadence formula's compass ------------------------------------------------------------------------------

def check_an_interior_formula_moves_an_octave_to_stay_in_the_instrument() -> None:
    """MUST REJECT Bm/16 bar 65: a 1-3-5 formula seated from a B5 departure rises to F#6 over a harpsichord's F6; the
    formula keeps its shape an octave lower. Where it fits, the walk's departure stands."""
    degrees = (1, 3, 5)
    octave: int = next(o for o in range(10) if _degree_octave_midi(degree=1, octave=o, key="Bm") == 83)
    pitches = lambda octs: [_degree_octave_midi(degree=d, octave=o, key="Bm") for d, o in zip(degrees, octs)]  # noqa: E731
    assert max(pitches(seat_formula(degrees=degrees, name="t", key="Bm", departure_octave=octave))) == 90
    moved = formula_in_compass(degrees=degrees, name="t", key="Bm", departure_octave=octave, compass=(29, 89))
    assert pitches(moved) == [71, 74, 78]
    kept = formula_in_compass(degrees=degrees, name="t", key="Bm", departure_octave=octave, compass=(29, 96))
    assert pitches(kept) == [83, 86, 90]
    with pytest.raises(AssertionError, match="compass"):
        formula_in_compass(degrees=degrees, name="t", key="Bm", departure_octave=octave, compass=(80, 85))


# --- 4. the chord-stepping seat ------------------------------------------------------------------------------------

def check_a_chord_stepping_topic_is_seated_in_its_compass() -> None:
    """MUST REJECT Gm/51: a chord stepping whose moving tune starts five steps over an anchor near the band's top
    (MIDI 93 over 89) left `next_pair` nothing; it is seated from a chord tone that keeps it in, and moves on."""
    pm = key_pos_midi(key="C")
    plan = TwoTuneBar(rule="chord_stepping", start=True, upper_first=False, cell=5, move=-1, fixed_upper=False)
    base: int = 31                                                         # F4: the IV chord's root
    anchor: int = next(p for p in range(80) if pm(p) == 81)                # A5, a chord tone; A5 + 5 steps = F6 (89)
    assert pm(_held_pair(plan=plan, fixed=anchor, base=base, direction=-1).upper) > 86   # the old seat: out
    tunes = seat(plan=plan, anchor=anchor, base=base, pos_midi=pm, low=55, high=86, pairs=3)
    assert 55 <= pm(tunes.lower) and pm(tunes.upper) <= 86
    on = next_pair(plan=plan, at=tunes, base=base, pos_midi=pm, low=55, high=86)
    assert 55 <= pm(on.lower) and pm(on.upper) <= 86


def _seats(*, degrees: tuple[int, ...], octave: int) -> bool:
    try:  # lawcheck: L001 test helper: probing which octaves the formula seat can pin
        seat_formula(degrees=degrees, name="t", key="Gm", departure_octave=octave)
    except AssertionError:
        return False
    return True


def check_a_formula_that_fits_is_never_seated_in_another_octave() -> None:
    """MUST REJECT the eager seat (Q1, fugue Gm/1303): at the highest octave the formula seat can pin, a formula that
    fits returns as it is, without seating the octave above it, which `seat_formula` cannot pin."""
    degrees = (5, 4, 3, 2, 1)
    top: int = max(o for o in range(12) if _seats(degrees=degrees, octave=o))
    assert not _seats(degrees=degrees, octave=top + 1)
    assert formula_in_compass(degrees=degrees, name="t", key="Gm", departure_octave=top, compass=(0, 127)) ==         seat_formula(degrees=degrees, name="t", key="Gm", departure_octave=top)
