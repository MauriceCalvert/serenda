"""The ARTICULATED ARRIVAL: the breath report's third interruption (`checker.breath_report`; the ceiling census's (c),
`output/nvoice_parts/br/ceiling/ours.md`, read from the surface alone).

An arrival is the key-free surface clausula the ceiling census shares with its Bach census: on a strong beat
(`theory.metre.is_strong_beat_onset`, the one statement of where the accents fall) the bass ATTACKS a pitch class a
fifth below its previous attack (5 -> 1), and the top voice sounds that root or its third, reached by step. The
piece's first bar and its last two are not searched: the close is the end of the piece, not an interior arrival.

It INTERRUPTS the motion when the surface articulates it: the top or the bass lands on a note at least twice its own
context median and two running values long, and either such a landing lasts a felt beat (the motion THINS, Bach's
practice at an interior cadence of his running-figure movements: one voice lands long while the figure runs on) or
both voices land long together. The interruption is [the arrival, the arrival + one felt beat).

Pure: no tempo (the report converts to seconds), no plan, no key. A one-voice surface has no arrival (the clausula
needs a top and a bass).
"""
from bisect import bisect_right
from collections import Counter
from collections.abc import Mapping, Sequence
from fractions import Fraction
from statistics import median

from theory.metre import bar_length, is_strong_beat_onset

# The census's measures, kept as measured (`ours.md` "What was measured", (c)): a landing note is LONG at twice its
# voice's context median and two running values (the modal duration); the context is the two bars before the
# approach window, which is half a bar where a bar lasts at least a dotted minim, else the bar.
_LONG_TO_CONTEXT: int = 2
_LONG_RUNNING_VALUES: int = 2
_CONTEXT_BARS: int = 2
_HALF_BAR_FROM: Fraction = Fraction(3, 4)
# A clausula's top reaches its note by step: a semitone or a tone.
_STEP: tuple[int, int] = (1, 2)
# The top sounds the arrival's root or its third (pitch classes above the bass's root).
_ROOT_OR_THIRD: tuple[int, int, int] = (0, 3, 4)
# The bass's previous attack lies a fifth above the arrival's root (5 -> 1), as a pitch class.
_FIFTH: int = 7
_OCTAVE: int = 12
# The last bars the search leaves to the close.
_CLOSE_BARS: int = 2

Sounding = tuple[Fraction, Fraction, int]          # one note: (onset, duration, MIDI pitch), whole notes


def articulated_arrivals(*, surface: Mapping[int, Sequence[Sounding]], metre: tuple[int, int],
                         felt: Fraction) -> list[tuple[Fraction, Fraction]]:
    """Every articulated arrival of *surface* (voice -> its notes in (onset, pitch) order) as the interval
    [arrival, arrival + *felt*) it interrupts."""
    if len(surface) < 2:
        return []
    ranked = sorted(surface.values(), key=lambda notes: median(p for _o, _d, p in notes))
    top, bass = ranked[-1], ranked[0]
    bl = bar_length(metre=metre)
    last_bar = int(max(o for notes in surface.values() for o, _d, _p in notes) // bl) + 1
    unit = Counter(d for notes in surface.values() for _o, d, _p in notes).most_common(1)[0][0]
    return [(t, t + felt) for t in _clausulae(top=top, bass=bass, metre=metre, last_bar=last_bar)
            if _articulated(voices=(top, bass), t=t, bl=bl, unit=unit, felt=felt)]


def _clausulae(*, top: Sequence[Sounding], bass: Sequence[Sounding], metre: tuple[int, int],
               last_bar: int) -> list[Fraction]:
    """The key-free clausula points: a strong-beat bass attack 5 -> 1, the top on its root or third by step."""
    bl = bar_length(metre=metre)
    out: list[Fraction] = []
    for i in range(1, len(bass)):
        t, root = bass[i][0], bass[i][2] % _OCTAVE
        if (bass[i - 1][0] == t or not bl <= t < (last_bar - _CLOSE_BARS) * bl or not is_strong_beat_onset(t, metre)
                or (bass[i - 1][2] - root) % _OCTAVE != _FIFTH):
            continue
        k = bisect_right(top, t, key=lambda n: n[0])      # top[k - 1]: the top's last attack at or before t
        reached = k >= 2 and abs(top[k - 1][2] - top[k - 2][2]) in _STEP
        if reached and (top[k - 1][2] - root) % _OCTAVE in _ROOT_OR_THIRD:
            out.append(t)
    return out


def _articulated(*, voices: tuple[Sequence[Sounding], Sequence[Sounding]], t: Fraction, bl: Fraction,
                 unit: Fraction, felt: Fraction) -> bool:
    """The top or the bass lands LONG at *t* and lasts a felt beat, or both land long together."""
    window = bl / 2 if bl >= _HALF_BAR_FROM else bl
    longs: list[Fraction] = []
    for voice in voices:
        landed = next((n for n in voice if abs(n[0] - t) <= unit / 2), None)
        context = [d for o, d, _p in voice if t - window - _CONTEXT_BARS * bl <= o < t - window]
        if landed is not None and context and landed[1] >= max(_LONG_TO_CONTEXT * median(context),
                                                                _LONG_RUNNING_VALUES * unit):
            longs.append(landed[1])
    return len(longs) == len(voices) or any(d >= felt for d in longs)
