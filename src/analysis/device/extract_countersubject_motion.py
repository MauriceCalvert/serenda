"""The line tables of the countersubject-figure mine (pure).

  * `strong_attack_verticals` -- at every countersubject attack on a STRONG beat (beat 1, and beat 3
    of a four-beat bar) against the answer note sounding then, |CS - answer| mod 12 grouped: 0
    unison-octave; 3, 4 third; 8, 9 sixth; 7 fifth; 5 fourth; 1, 2, 10, 11 second-seventh; 6
    tritone. An attack over an answer rest has no vertical.
  * `skeleton_moves` / `skeleton_turns` -- the countersubject pitch SOUNDING at each whole beat
    (attacked or held); between adjacent beats that both sound: repeat (same MIDI), step (0-1
    letters, the pitch changing), third (2), fourth-fifth (3-4), sixth+ (>= 5). The directions of
    consecutive non-repeat moves continue or turn; a beat in a rest breaks the line.
  * `note_moves` / `note_turns` -- over consecutive countersubject attacks in the window: repeat (0
    st), step (1-2 st), leap (>= 3 st); consecutive non-repeat moves continue or turn (a repeat is not
    a move).
  * `leap_sizes` -- each leap's size in diatonic letters, 2 (a third) to 7 (an octave). An augmented
    second (1 letter, 3 st) and anything wider than an octave (> 7 letters) are excluded and counted.
"""
from __future__ import annotations

from analysis.device.countersubject_types import (
    OCTAVE_SEMITONES, STEP_MAX_SEMITONES, CsNote, CsWindow,
)
from common.constants import DIATONIC_DEGREE_COUNT

LEAP_AUGMENTED_SECOND: str = "leap_sizes: augmented second (1 diatonic step)"
LEAP_WIDER_THAN_OCTAVE: str = "leap_sizes: wider than an octave (> 7 diatonic steps)"
_VERTICALS: tuple[str, ...] = (
    "unison-octave", "third", "sixth", "fifth", "fourth", "second-seventh", "tritone")
_VERTICAL_OF_IC: tuple[str, ...] = (
    "unison-octave", "second-seventh", "second-seventh", "third", "third", "fourth", "tritone",
    "fifth", "sixth", "sixth", "second-seventh", "second-seventh")
_SKELETON_MOVES: tuple[str, ...] = ("repeat", "step", "third", "fourth-fifth", "sixth+")
_TURNS: tuple[str, ...] = ("continue", "turn")
_THIRD_STEPS: int = 2
_FIFTH_STEPS: int = 4


def strong_attack_verticals(windows: tuple[CsWindow, ...]) -> dict[str, int]:
    """The vertical at each strong-beat countersubject attack."""
    out: dict[str, int] = dict.fromkeys(_VERTICALS, 0)
    for w in windows:
        for c in w.cs:
            a: CsNote | None = w.ans_line.sounding(c.onset)
            if a is None or not w.is_strong(c.onset):
                continue
            out[_VERTICAL_OF_IC[abs(c.midi - a.midi) % OCTAVE_SEMITONES]] += 1
    return out


def _turns(directions: list[bool], into: dict[str, int]) -> None:
    """Add one unbroken run of move directions (True = up) to the continue / turn counts."""
    same: int = sum(p == q for p, q in zip(directions, directions[1:]))
    into["continue"] += same
    into["turn"] += max(len(directions) - 1, 0) - same


def _skeleton_move(x: CsNote, y: CsNote) -> str:
    """The class of the move between two beat-sounding pitches."""
    steps: int = abs(y.pos - x.pos)
    if y.midi == x.midi:
        return "repeat"
    if steps <= 1:
        return "step"
    if steps == _THIRD_STEPS:
        return "third"
    return "fourth-fifth" if steps <= _FIFTH_STEPS else "sixth+"


def skeleton(windows: tuple[CsWindow, ...]) -> tuple[dict[str, int], dict[str, int]]:
    """skeleton_moves and skeleton_turns."""
    moves: dict[str, int] = dict.fromkeys(_SKELETON_MOVES, 0)
    turns: dict[str, int] = dict.fromkeys(_TURNS, 0)
    for w in windows:
        directions: list[bool] = []
        sounding: list[CsNote | None] = [w.cs_line.sounding(b) for b in w.whole_beats()]
        for x, y in zip(sounding, sounding[1:]):
            if x is None or y is None:
                _turns(directions, turns)
                directions = []
                continue
            moves[_skeleton_move(x, y)] += 1
            if y.midi != x.midi:
                directions.append(y.midi > x.midi)
        _turns(directions, turns)
    return moves, turns


def _leap(x: CsNote, y: CsNote, *, sizes: dict[int, int], excluded: dict[str, int]) -> None:
    """File one leap under its diatonic size, or count why it is excluded."""
    steps: int = abs(y.pos - x.pos)
    assert steps > 0, f"a {abs(y.midi - x.midi)}-semitone leap on one letter: the spelling is broken"
    if steps < _THIRD_STEPS:
        excluded[LEAP_AUGMENTED_SECOND] += 1
        return
    if steps > DIATONIC_DEGREE_COUNT:
        excluded[LEAP_WIDER_THAN_OCTAVE] += 1
        return
    sizes[steps] += 1


def note_motion(windows: tuple[CsWindow, ...]) -> tuple[
        dict[str, int], dict[str, int], dict[int, int], dict[str, int]]:
    """note_moves, note_turns, leap_sizes and the leap exclusions."""
    moves: dict[str, int] = {"repeat": 0, "step": 0, "leap": 0}
    turns: dict[str, int] = dict.fromkeys(_TURNS, 0)
    sizes: dict[int, int] = dict.fromkeys(range(_THIRD_STEPS, DIATONIC_DEGREE_COUNT + 1), 0)
    excluded: dict[str, int] = dict.fromkeys((LEAP_AUGMENTED_SECOND, LEAP_WIDER_THAN_OCTAVE), 0)
    for w in windows:
        cs: tuple[CsNote, ...] = w.cs
        _turns([y.midi > x.midi for x, y in zip(cs, cs[1:]) if y.midi != x.midi], turns)
        for x, y in zip(cs, cs[1:]):
            size: int = abs(y.midi - x.midi)
            kind: str = "repeat" if size == 0 else "step" if size <= STEP_MAX_SEMITONES else "leap"
            moves[kind] += 1
            if kind == "leap":
                _leap(x, y, sizes=sizes, excluded=excluded)
    return moves, turns, sizes, excluded
