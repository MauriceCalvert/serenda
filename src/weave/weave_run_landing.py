# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The landing's APPROACH tone (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.4, S8.13.12): a crotchet
on beat 4, a planned chord tone reached by step or a consonant leap, left to the part's aim by step or a consonant
leap within a sixth; a raised pitch class it holds resolves up a semitone to its aim, or the tone is refused (never a
parked half note: Bob's "every phrase ends with the same formula"). The landing's nodes: ``weave_ep_land``.
"""
from fractions import Fraction

from theory.grid_harmony import degree_of_pc
from weave.weave_note import Placed
from weave.weave_walk_frame import Frame


_STEP_MAX: int = 2
_LEAPS: frozenset[int] = frozenset({3, 4, 5, 7, 8, 9, 12})     # the consonant leaps, semitones
_SIXTH: int = 9
_OCTAVE: int = 12


def approach(fr: Frame, part: int, last: int, t: Fraction) -> list[Placed]:
    """The approach tones on beat 4, ranked: by step, then the smallest consonant leap, lower first."""
    slot = fr.slot(t)
    lo, hi = fr.cx.compass[part]
    aim: int | None = fr.aim.get(part)
    out: list[tuple[int, int]] = []
    for pitch in range(max(lo, last - _OCTAVE), min(hi, last + _OCTAVE) + 1):
        move: int = abs(pitch - last)
        if pitch % 12 not in slot.chord_pcs or not (0 < move <= _STEP_MAX or move in _LEAPS):  # lawcheck: L028 a pitch class
            continue
        if aim is not None and not (0 < abs(aim - pitch) <= _STEP_MAX or abs(aim - pitch) in _LEAPS
                                    and abs(aim - pitch) <= _SIXTH):
            continue
        if (pitch - 1) % 12 in slot.raised_natural_pcs and (aim is None or aim - pitch != 1):  # lawcheck: L028 the natural below a raised pitch class
            continue
        out.append(((0 if move <= _STEP_MAX else move), pitch))
    return [Placed(pitch=p, onset=t, duration=fr.beat, voice=part, degree=degree_of_pc(pc=p % 12, key=fr.cx.key),  # lawcheck: L028 a pitch class
                   role="landing", prov="land.tone", local_key=fr.cx.key) for _m, p in sorted(out)]
