# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk GOES SOMEWHERE (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.11-S8.13.12; Bob's "goes
around, not somewhere", "noodles on a D chord", "pumps octaves") -- PREFERENCES since his ruling of 2026-10-07
(S8.13.17), each function counting its BREACHES over the line so far:

- **GS1**: no pitch recurs within a half bar and its arrival (its notes and the next half bar's seat, all distinct).
- **GS2**: each bar's first seat a minor third or more from the previous bar's and in another pitch class (an octave
  return is no move), toward the aim while the aim lies beyond a fifth.
- **GS3**: where the plan HOLDS a chord over two half bars, the bass crosses them in ONE direction.
- **GS4**: at most one octave leap a bar, never in two consecutive half bars (Bach's episode bass: octaves .10).
- **R6** (S8.13.9): no half bar repeats the previous half bar's pitches.
"""
from collections.abc import Sequence

from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote

_BAR_MOVE: int = 3              # semitones: a bar's net seat motion, at least a minor third (GS2)
_AIM_FAR: int = 7               # semitones: beyond a fifth from the aim, the bar moves toward it (GS2)
_OCTAVE: int = 12
_HELD_MIN: int = 3              # GS3 reads a held span of three notes or more
_QUAVERS_A_HALF: int = 4


def half_of(fr: Frame, n: BassNote) -> int:
    """The index into ``fr.halves`` of the half bar *n* sounds in."""
    return int((n.onset - fr.halves[0]) // fr.half)


def spread(fr: Frame, line: Sequence[BassNote], idx: Sequence[int]) -> int:
    """The breaches of a once-a-bar, never-in-consecutive-half-bars law at the line's indices *idx*: every extra one
    in a bar, and every half bar whose next also holds one (N1, the circle, GS4)."""
    bars: list[int] = [fr.bar_index(line[i].onset) for i in idx]
    hs: set[int] = {half_of(fr, line[i]) for i in idx}
    return sum(bars.count(b) - 1 for b in set(bars)) + sum(1 for h in hs if h + 1 in hs)


def _by_half(fr: Frame, line: Sequence[BassNote]) -> list[list[int]]:
    halves: dict[int, list[int]] = {}
    for n in line:
        halves.setdefault(half_of(fr, n), []).append(n.pitch)
    return [halves[h] for h in sorted(halves)]


def gs1_r6(fr: Frame, line: Sequence[BassNote]) -> int:
    """GS1's and R6's breaches (module docstring)."""
    pairs = list(zip(_by_half(fr, line), _by_half(fr, line)[1:]))
    return sum(1 for a, b in pairs if len(set(a + b[:1])) < len(a) + 1) + \
        sum(1 for a, b in pairs if a == b and len(a) == _QUAVERS_A_HALF)


def gs2(fr: Frame, line: Sequence[BassNote]) -> int:
    """GS2's breaches (module docstring)."""
    seats: dict[int, int] = {}
    for n in line:
        if n.onset in fr.halves and (n.onset - (fr.ep.start_bar - 1) * fr.bar) % fr.bar == 0:
            seats.setdefault(fr.bar_index(n.onset), n.pitch)
    aim: int | None = fr.aim.get(fr.foundation)
    bars: list[int] = sorted(seats)
    out: int = 0
    for u, v in zip(bars, bars[1:]):
        move: int = seats[v] - seats[u]
        away: bool = aim is not None and abs(aim - seats[u]) > _AIM_FAR and move * (aim - seats[u]) < 0
        out += int(abs(move) < _BAR_MOVE or move % _OCTAVE == 0 or away)  # lawcheck: L028 an octave return is no move
    return out


def gs3(fr: Frame, line: Sequence[BassNote]) -> int:
    """GS3's breaches (module docstring)."""
    out: int = 0
    for k in range(1, len(fr.halves)):
        if fr.slots[k].chord_pcs != fr.slots[k - 1].chord_pcs:
            continue
        span: list[int] = [n.pitch for n in line if fr.halves[k - 1] <= n.onset <= fr.halves[k] + fr.half]
        ivs: list[int] = [b - a for a, b in zip(span, span[1:])]
        out += int(len(span) >= _HELD_MIN and any(i > 0 for i in ivs) and any(i < 0 for i in ivs))
    return out


def gs4(fr: Frame, line: Sequence[BassNote]) -> int:
    """GS4's breaches (module docstring)."""
    return spread(fr, line, [i + 1 for i, (a, b) in enumerate(zip(line, line[1:])) if abs(b.pitch - a.pitch) == _OCTAVE])
