# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk GOES SOMEWHERE (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.11-S8.13.12; Bob's "goes around, not
somewhere", "noodles on a D chord", "pumps octaves"), each a LAW on the line so far:

- **GS1**: no pitch recurs within a half bar and its arrival (its notes and the next half bar's seat, all distinct).
- **GS2**: each bar's first seat a minor third or more from the previous bar's and in another pitch class (an octave
  return is no move), toward the aim while the aim lies beyond a fifth.
- **GS3**: where the plan HOLDS a chord over two half bars, the bass crosses them in ONE direction.
- **GS4**: at most one octave leap a bar, never in two consecutive half bars (Bach's episode bass: octaves .10).
"""
from collections.abc import Sequence

from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote

_BAR_MOVE: int = 3              # semitones: a bar's net seat motion, at least a minor third (GS2)
_AIM_FAR: int = 7               # semitones: beyond a fifth from the aim, the bar moves toward it (GS2)
_OCTAVE: int = 12
_HELD_MIN: int = 3              # GS3 reads a held span of three notes or more


def _seat_moves_ok(fr: Frame, line: Sequence[BassNote]) -> bool:
    """GS2 (module docstring)."""
    seats: dict[int, int] = {}
    for n in line:
        if n.onset in fr.halves and (n.onset - (fr.ep.start_bar - 1) * fr.bar) % fr.bar == 0:
            seats.setdefault(fr.bar_index(n.onset), n.pitch)
    aim: int | None = fr.aim.get(fr.foundation)
    bars: list[int] = sorted(seats)
    for u, v in zip(bars, bars[1:]):
        move: int = seats[v] - seats[u]
        if abs(move) < _BAR_MOVE or move % _OCTAVE == 0:  # lawcheck: L028 an octave return is no move (pitch class)
            return False
        if aim is not None and abs(aim - seats[u]) > _AIM_FAR and move * (aim - seats[u]) < 0:
            return False
    return True


def held_chord_ok(fr: Frame, line: Sequence[BassNote]) -> bool:
    """GS3 (module docstring)."""
    for k in range(1, len(fr.halves)):
        if fr.slots[k].chord_pcs != fr.slots[k - 1].chord_pcs:
            continue
        lo, hi = fr.halves[k - 1], fr.halves[k] + fr.half
        span: list[int] = [n.pitch for n in line if lo <= n.onset <= hi]
        ivs: list[int] = [b - a for a, b in zip(span, span[1:])]
        if len(span) >= _HELD_MIN and any(i > 0 for i in ivs) and any(i < 0 for i in ivs):
            return False
    return True


def goes_somewhere(fr: Frame, by_half: dict[int, list[int]], hs: Sequence[int], line: Sequence[BassNote]) -> bool:
    """GS1, GS2 and GS3 over the line so far, *by_half* its pitches per half bar (keys *hs*, ascending)."""
    for a, b in zip(hs, hs[1:]):
        window: list[int] = by_half[a] + by_half[b][:1]
        if len(set(window)) < len(window):
            return False
    return _seat_moves_ok(fr, line) and held_chord_ok(fr, line)


def octaves_ok(fr: Frame, line: Sequence[BassNote]) -> bool:
    """GS4 (module docstring)."""
    hits = [(b.onset, fr.bar_index(b.onset)) for a, b in zip(line, line[1:]) if abs(b.pitch - a.pitch) == _OCTAVE]
    bars: list[int] = [u for _t, u in hits]
    if any(bars.count(u) > 1 for u in bars):
        return False
    halves: list[int] = [int((t - fr.halves[0]) // fr.half) for t, _u in hits]
    return not any(h + 1 in halves for h in halves)
