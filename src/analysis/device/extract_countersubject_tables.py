"""The per-beat tables of the countersubject-figure mine (pure), and `tabulate`, which builds every
table the YAML carries.

Each reads the whole beats lying WHOLLY inside a window (`CsWindow.whole_beats`):
  * `beat_attacks` -- the answer's attacks STARTING in the beat against the countersubject's, each
    bucketed 0/1/2/3/4+.
  * `figures_by_attacks` -- the countersubject figure of the beat, under the bucket of its attack
    count: rest (nothing sounding) and hold (a note sustains) at 0; single at 1; two-step (1-2 st),
    two-leap, two-octave, or repeat (every move 0) at 2; repeat, run (steps one way), turn (steps,
    turning), arpeggio (every move 3-5 st) or mixed at 3 and 4+.
  * `beat_patterns` -- 4/4 windows only: the crotchet beat's struck 16th slots as '1'/'0' characters
    ('1010'), keyed by its attack count k. A beat with an attack off the 16th grid (a triplet, a 32nd)
    is excluded and counted; a beat with no attack is not recorded.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.device.countersubject_types import (
    OCTAVE_SEMITONES, STEP_MAX_SEMITONES, CsNote, CsTables, CsWindow,
)
from analysis.device.extract_countersubject_motion import (
    note_motion, skeleton, strong_attack_verticals,
)

TOP_BUCKET: int = 4
OFF_GRID: str = "beat_patterns: 4/4 beat with a CS attack off the 16th grid"
_PATTERN_METRE: tuple[int, int] = (4, 4)
_SIXTEENTH: Fraction = Fraction(1, 16)
_PAIR: int = 2
_ARPEGGIO_MAX: int = 5
_LONG: tuple[str, ...] = ("repeat", "run", "turn", "arpeggio", "mixed")
_FIGURES_OF_BUCKET: dict[int, tuple[str, ...]] = {
    0: ("rest", "hold"), 1: ("single",), 2: ("two-step", "two-leap", "two-octave", "repeat"),
    3: _LONG, 4: _LONG}


def _figure(notes: tuple[CsNote, ...], *, held: bool) -> str:
    """The beat's figure (module docstring)."""
    if not notes:
        return "hold" if held else "rest"
    if len(notes) == 1:
        return "single"
    moves: list[int] = [b.midi - a.midi for a, b in zip(notes, notes[1:])]
    if not any(moves):
        return "repeat"
    if len(notes) == _PAIR:
        size: int = abs(moves[0])
        return ("two-step" if size <= STEP_MAX_SEMITONES
                else "two-octave" if size % OCTAVE_SEMITONES == 0 else "two-leap")
    if all(0 < abs(m) <= STEP_MAX_SEMITONES for m in moves):
        return "run" if len({m > 0 for m in moves}) == 1 else "turn"
    return "arpeggio" if all(STEP_MAX_SEMITONES < abs(m) <= _ARPEGGIO_MAX for m in moves) else "mixed"


def _pattern(start: Fraction, notes: tuple[CsNote, ...], width: int) -> str | None:
    """The struck 16th slots of a beat `width` 16ths long, or None when an attack is off the grid."""
    places: list[Fraction] = [(n.onset - start) / _SIXTEENTH for n in notes]
    if any(p.denominator != 1 for p in places):
        return None
    struck: set[int] = {int(p) for p in places}
    return "".join("1" if i in struck else "0" for i in range(width))


def _beat_tables(windows: tuple[CsWindow, ...]) -> tuple[
        list[list[int]], dict[int, dict[str, int]], dict[int, dict[str, int]], dict[str, int]]:
    """beat_attacks, beat_patterns, figures_by_attacks, and the beat tally with its exclusion."""
    attacks: list[list[int]] = [[0] * (TOP_BUCKET + 1) for _ in range(TOP_BUCKET + 1)]
    patterns: dict[int, dict[str, int]] = {k: {} for k in range(1, TOP_BUCKET + 1)}
    figures = {k: dict.fromkeys(names, 0) for k, names in _FIGURES_OF_BUCKET.items()}
    tally: dict[str, int] = {"beats": 0, "beats_4_4": 0, OFF_GRID: 0}
    for w in windows:
        for start in w.whole_beats():
            cs: tuple[CsNote, ...] = w.cs_line.between(start, start + w.beat)
            k: int = min(len(cs), TOP_BUCKET)
            attacks[min(len(w.ans_line.between(start, start + w.beat)), TOP_BUCKET)][k] += 1
            figure: str = _figure(cs, held=w.cs_line.sounding(start) is not None)
            assert figure in figures[k], f"{w.label}: a {figure!r} beat of {len(cs)} attacks"
            figures[k][figure] += 1
            tally["beats"] += 1
            if w.metre != _PATTERN_METRE:
                continue
            tally["beats_4_4"] += 1
            pattern: str | None = _pattern(start, cs, int(w.beat / _SIXTEENTH))
            tally[OFF_GRID] += pattern is None
            if pattern is None or not cs:
                continue
            patterns[k][pattern] = patterns[k].get(pattern, 0) + 1
    return attacks, {k: dict(sorted(v.items())) for k, v in patterns.items()}, figures, tally


def tabulate(windows: tuple[CsWindow, ...]) -> CsTables:
    """Every table the YAML carries, over the used windows."""
    attacks, patterns, figures, tally = _beat_tables(windows)
    note_moves, note_turns, leap_sizes, leap_excluded = note_motion(windows)
    skeleton_moves, skeleton_turns = skeleton(windows)
    return CsTables(
        beat_attacks=tuple(tuple(row) for row in attacks), beat_patterns=patterns,
        figures_by_attacks=figures, strong_attack_verticals=strong_attack_verticals(windows),
        skeleton_moves=skeleton_moves, skeleton_turns=skeleton_turns, note_moves=note_moves,
        note_turns=note_turns, leap_sizes=leap_sizes, beats=tally["beats"],
        beats_4_4=tally["beats_4_4"], excluded={OFF_GRID: tally[OFF_GRID], **leap_excluded})
