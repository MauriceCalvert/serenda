# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walking bass AGAINST THE FIXED UPPER PARTS (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3, as amended in
its build record S8.13.10):

- **No crossing, no meeting**: every bass note lies below the lowest upper note sounding at its onset.
- **Consonance on the beat**: a bass note on a beat is consonant with every upper CHORD tone sounding over it. An
  upper NON-chord tone (a suspension, an appoggiatura, a passing tone -- admitted only where it resolves by step,
  S8.13.9 R7) carries its own dissonance against the bass, as in Bach (S8.13.10, sinfonia C 1 bar 5: 0 of 1,979
  seats were lawful before it).
- **Off the beat**: a bass CHORD tone dissonant with an upper chord tone is ARPEGGIATION and free (S8.13.10, fugue4
  bar 10); a bass NON-chord tone so dissonant is a passing tone, entered and left by step.
- **No parallel perfects** with either upper part, note to note.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from weave.weave_walk_frame import Frame

_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})     # above the bass, mod 12 (a fourth is not)
_PERFECT: frozenset[int] = frozenset({0, 7})
_STEP_MAX: int = 2              # semitones: a step


def sounding(notes: Sequence[Note], voice: int, t: Fraction) -> Note | None:
    return next((n for n in notes if n.voice == voice and n.onset <= t < n.onset + n.duration), None)


def lowest_upper(uppers: Sequence[Note], t: Fraction) -> int | None:
    pitches: list[int] = [n.pitch for n in uppers if n.onset <= t < n.onset + n.duration]
    return min(pitches) if pitches else None


def _treated(fr: Frame, bass: Sequence[Note], i: int, uppers: Sequence[Note]) -> bool:
    """Bass note *i* is consonant with, or lawfully dissonant against, every upper part (module docstring)."""
    n: Note = bass[i]
    chord: frozenset[int] = fr.slot(n.onset).chord_pcs
    for v in fr.run_parts:
        u: Note | None = sounding(uppers, v, n.onset)
        if u is None or (u.pitch - n.pitch) % 12 in _CONSONANT or u.pitch % 12 not in chord:  # lawcheck: L028 interval and pitch classes
            continue
        if n.onset % fr.beat == 0:
            return False
        if n.pitch % 12 in chord:  # lawcheck: L028 an off-beat bass CHORD tone: arpeggiation, free
            continue
        prev, nxt = (bass[i - 1] if i else None), (bass[i + 1] if i + 1 < len(bass) else None)
        if prev is None or nxt is None or abs(n.pitch - prev.pitch) > _STEP_MAX or abs(nxt.pitch - n.pitch) > _STEP_MAX:
            return False
    return True


def _parallel(fr: Frame, a: Note, b: Note, uppers: Sequence[Note]) -> bool:
    for v in fr.run_parts:
        ua, ub = sounding(uppers, v, a.onset), sounding(uppers, v, b.onset)
        if ua is None or ub is None or ua.pitch == ub.pitch or a.pitch == b.pitch:
            continue
        ia, ib = (ua.pitch - a.pitch) % 12, (ub.pitch - b.pitch) % 12  # lawcheck: L028 interval classes
        if ia == ib and ia in _PERFECT:
            return True
    return False


def against_uppers(fr: Frame, bass: Sequence[Note], uppers: Sequence[Note]) -> bool:
    """The bass line *bass* obeys every law against the fixed *uppers* (module docstring)."""
    for n in bass:
        low: int | None = lowest_upper(uppers, n.onset)
        if low is not None and n.pitch >= low:
            return False
    if not all(_treated(fr, bass, i, uppers) for i in range(len(bass))):
        return False
    return not any(_parallel(fr, a, b, uppers) for a, b in zip(bass, bass[1:]))
