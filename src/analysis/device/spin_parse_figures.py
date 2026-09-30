"""The spin parser's FIGURE operations: the moves that take no material from the head (subject_quality_first.md P4;
operator ruling R4, 2026-09-29). The head-cell operations are `spin_parse_cells`; the segmentation that chooses
among both is `spin_parse`.

Levels are diatonic positions in C major / A minor letters (a level's letter is `level % 7`, C = 0), the
spelling the voice-faithful heads mine reads. Each function lists every segment its operation can make starting
at note *i*, one per legal end (the parse chooses the length), as (operation, last note index, parameters):

- osc: an ALTERNATION of two pitches (a b a b, 4 notes or more; counted, never drawn -- D006), or a PEDAL
  (a x a y a ..., the pedal struck 3 times or more under at least two different moving notes, ending on a
  pedal or on the moving note after it). Every moving note lies a third or more from the pedal: a note a
  step away is heard as the pedal's own neighbour, not a second voice, so a b a c a with b and c the
  pedal's neighbours is a turn (neigh), never a pedal -- BWV 861's Bb C Bb A Bb;
- leap_fill: a leap of a 4th or wider answered by 2 or more steps back, the leap either entering the operation
  (seam) or its first interval (inside);
- neigh: 3 to 5 steps turning at least once: a NEIGHBOUR (a b a) or a TURN (turn4, turn5: spanning a third
  about a middle note heard at least twice);
- arp: 3 notes or more, every interval a third or wider, all in one triad, else in one seventh chord --
  the chord whose root sounds (always unique when one holds the notes);
- run: 3 notes or more of steps in one direction.
"""
from collections.abc import Sequence

from common.constants import DIATONIC_DEGREE_COUNT
from theory.cell_sequence import diffs

Params = dict[str, int | str]
Candidate = tuple[str, int, Params]     # (operation, the index of its last note, its parameters)

_STEP: int = 1          # a diatonic step
_SKIP: int = 2          # a third: an arpeggio's narrowest interval
_LEAP: int = 3          # a fourth: a leap_fill's narrowest leap
_FIGURE_MIN: int = 3    # notes in the shortest run, neighbour or arpeggio
_NEIGH_MAX: int = 5     # notes in the longest turn
_TURN_SPAN: int = 2     # a turn spans a third
_OSC_MIN: int = 4       # notes in the shortest alternation
_PEDAL_MIN: int = 3     # pedal strikes in the shortest pedal
_FILL_MIN: int = 2      # steps in the shortest leap-fill answer
_CHORDS: tuple[tuple[str, tuple[int, ...]], ...] = (("triad", (0, 2, 4)), ("seventh", (0, 2, 4, 6)))


def _way(interval: int) -> str:
    return "up" if interval > 0 else "down"


def chord_of(levels: Sequence[int]) -> tuple[int, str] | None:
    """(root letter, 'triad' | 'seventh') of the one chord holding every level with its root sounding,
    triads before sevenths; None when no diatonic triad or seventh chord holds them all."""
    letters: set[int] = {level % DIATONIC_DEGREE_COUNT for level in levels}
    return next(((root, quality) for quality, members in _CHORDS for root in sorted(letters)
                 if letters <= {(root + m) % DIATONIC_DEGREE_COUNT for m in members}), None)


def _pedal_at(p: Sequence[int], i: int, end: int) -> Candidate | None:
    """The pedal on note *i* ending at note *end*, or None when its moving notes are one pitch (that is an
    alternation) or one of them is the pedal's neighbour (that is a turn)."""
    moving: list[int] = [p[x] for x in range(i + 1, end + 1, 2)]
    steps: list[int] = diffs(moving)
    if len(set(moving)) < 2 or any(abs(m - p[i]) < _SKIP for m in moving):
        return None
    way: str = "up" if min(steps) > 0 else "down" if max(steps) < 0 else "turning"
    return "osc", end, {"form": "pedal", "length": end - i + 1, "direction": way}


def _osc(p: Sequence[int], i: int) -> list[Candidate]:
    """Two-pitch alternations and pedals starting on note *i*."""
    last: int = i + 1
    while last + 1 < len(p) and p[last + 1] == p[last - 1] and p[last] != p[last - 1]:
        last += 1
    alternations: list[Candidate] = [("osc", end, {"form": "alternation", "length": end - i + 1})
                                     for end in range(i + _OSC_MIN - 1, last + 1)]
    strike: int = i
    while strike + 2 < len(p) and p[strike + 2] == p[i] and p[strike + 1] != p[i]:
        strike += 2
    ends = [end for pedal in range(i + 2 * (_PEDAL_MIN - 1), strike + 1, 2)
            for end in (pedal, pedal + 1) if end < len(p) and (end == pedal or p[end] != p[i])]
    return alternations + [c for c in (_pedal_at(p, i, end) for end in ends) if c is not None]


def _fill_end(p: Sequence[int], start: int, direction: int) -> int:
    """The last note of the steps in *direction* that follow note *start*."""
    end: int = start
    while end + 1 < len(p) and p[end + 1] - p[end] == direction:
        end += 1
    return end


def _leap_fill(p: Sequence[int], i: int) -> list[Candidate]:
    """Leap-fills starting on note *i*: the leap into *i* (seam) or out of it (inside), then its answer."""
    out: list[Candidate] = []
    for at, land in (("seam", i), ("inside", i + 1)):
        leap: int = p[land] - p[land - 1] if land < len(p) else 0
        if abs(leap) < _LEAP:
            continue
        last: int = _fill_end(p, land, -_STEP if leap > 0 else _STEP)
        out += [("leap_fill", end, {"leap": abs(leap), "direction": _way(leap), "fill": end - land, "at": at})
                for end in range(land + _FILL_MIN, last + 1)]
    return out


def _neigh_form(segment: Sequence[int]) -> str | None:
    """'neighbour', 'turn4' or 'turn5' for a stepwise turning segment, else None."""
    steps: list[int] = diffs(segment)
    turns: bool = any(a != b for a, b in zip(steps, steps[1:]))
    span: int = max(segment) - min(segment)
    if not turns or any(abs(s) != _STEP for s in steps):
        return None
    if span == _STEP:
        return "neighbour" if len(segment) == _FIGURE_MIN else None
    return f"turn{len(segment)}" if span == _TURN_SPAN and segment.count(min(segment) + _STEP) > 1 else None


def _neigh(p: Sequence[int], i: int) -> list[Candidate]:
    """Neighbours and turns starting on note *i*."""
    ends = range(i + _FIGURE_MIN - 1, min(len(p), i + _NEIGH_MAX))
    forms = [(end, _neigh_form(p[i:end + 1])) for end in ends]
    return [("neigh", end, {"form": form, "direction": _way(p[i + 1] - p[i])}) for end, form in forms if form]


def _arp(p: Sequence[int], i: int) -> list[Candidate]:
    """Broken chords starting on note *i*."""
    last: int = i
    while last + 1 < len(p) and abs(p[last + 1] - p[last]) >= _SKIP and chord_of(p[i:last + 2]) is not None:
        last += 1
    out: list[Candidate] = []
    for end in range(i + _FIGURE_MIN - 1, last + 1):
        steps: list[int] = diffs(p[i:end + 1])
        shape: str = "up" if min(steps) > 0 else "down" if max(steps) < 0 else "turning"
        root, quality = chord_of(p[i:end + 1])
        out.append(("arp", end, {"length": end - i + 1, "shape": shape, "root": root, "quality": quality}))
    return out


def _run(p: Sequence[int], i: int) -> list[Candidate]:
    """Runs starting on note *i*."""
    step: int = p[i + 1] - p[i] if i + 1 < len(p) else 0
    last: int = _fill_end(p, i, step) if abs(step) == _STEP else i
    return [("run", end, {"length": end - i + 1, "direction": _way(step)})
            for end in range(i + _FIGURE_MIN - 1, last + 1)]


def figure_candidates(p: Sequence[int], i: int) -> list[Candidate]:
    """Every figure-operation segment starting on note *i*, in the parser's tie order."""
    return _osc(p, i) + _leap_fill(p, i) + _neigh(p, i) + _arp(p, i) + _run(p, i)
