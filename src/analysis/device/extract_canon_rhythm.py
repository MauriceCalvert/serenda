# Duration convention: whole-note units.

"""The per-VOICE half of the canon rhythm mine (spec S0.3): one actuator's attack rhythm, its
silences and its sliding 2-bar windows.

The measurement the design's section 2.1 table is made of. An IOI is the interval between
consecutive ONSETS (`Offset`, the quantised movement-relative position); a REST is the gap between
a note's RELEASE and the next attack, which is why the caller passes each note's SOUNDING length
separately -- `Duration` in the corpus is the inter-onset interval, so it can never show a rest
(CLAUDE.md). The 2-bar window is the unit the composer draws at: it asks whether a canonic voice
held a minim, held a crotchet, or breathed, in the two bars a subject frame spans.

Pure: no corpus, no IO. The DB reader is `extract_canon_rhythm_io`, the pooling
`extract_canon_rhythm_table`.
"""

from fractions import Fraction

from analysis.device.canon_rhythm_types import VoiceRhythm
from common.constants_canon import CANON_REST_MIN, CANON_WINDOW_REST_MIN
from theory.metre import metre_class

_WINDOW_BARS: int = 2
_MINIM: Fraction = Fraction(1, 2)
_QUARTER: Fraction = Fraction(1, 4)


def _windows(
    *, onsets: tuple[Fraction, ...], iois: tuple[Fraction, ...], gaps: tuple[Fraction, ...],
    bar: Fraction,
) -> tuple[tuple[bool, bool, bool], ...]:
    """One `(has_minim, has_quarter, has_rest)` triple per sliding 2-bar window, stepping ONE bar
    from the voice's first onset. An event belongs to the window its ONSET falls in."""
    first, last = onsets[0], onsets[-1]
    steps: int = int((last - first) / bar) + 1
    out: list[tuple[bool, bool, bool]] = []
    for k in range(steps):
        lo: Fraction = first + k * bar
        hi: Fraction = lo + _WINDOW_BARS * bar
        inside = [i for i in range(len(iois)) if lo <= onsets[i] < hi]
        out.append((
            any(iois[i] >= _MINIM for i in inside),
            any(iois[i] >= _QUARTER for i in inside),
            any(gaps[i] >= CANON_WINDOW_REST_MIN for i in inside)))
    return tuple(out)


def voice_rhythm(
    *, movement: int, ordinal: int, role: str, metre: tuple[int, int], bar: Fraction,
    onsets: tuple[Fraction, ...], soundings: tuple[Fraction, ...],
) -> VoiceRhythm:
    """One actuator measured: its inter-onset intervals, the gaps that count as rests, and its
    sliding 2-bar windows. Refuses a voice too short to carry an interval (L021)."""
    assert len(onsets) == len(soundings) >= 2, (
        f"movement {movement} actuator ordinal {ordinal} has {len(onsets)} note(s) and "
        f"{len(soundings)} sounding length(s); a rhythm needs at least two attacks, paired")
    iois = tuple(onsets[i + 1] - onsets[i] for i in range(len(onsets) - 1))
    gaps = tuple(onsets[i + 1] - (onsets[i] + soundings[i]) for i in range(len(onsets) - 1))
    rests = tuple(g for g in gaps if g >= CANON_REST_MIN)
    return VoiceRhythm(
        movement=movement, ordinal=ordinal, role=role, metre_class=metre_class(metre=metre),
        iois=iois, rests=rests,
        windows=_windows(onsets=onsets, iois=iois, gaps=gaps, bar=bar),
        longest_ioi=max(iois),
        rest_share=float(sum(rests, Fraction(0)) / sum(iois, Fraction(0))))
