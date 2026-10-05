"""The skeleton gate for harmonising a GIVEN tune (partite_genre.md S3.4; the cantus variation Form asks for its
tune's harmonisations through `subject_dcp_import.admitting_skeletons(tune_raises=True)`): a skeleton is refused when a tune note the tune RAISES
is not licensed in its slot by the piece checker's own warrant, or when a chord in its slot or a neighbouring one
sounds that degree's NATURAL form.

Bob heard the second on the 8-bar Scarborough invention: the skeleton `i III V VI iv VI V i` puts VI, a B-flat
chord, in bar 6, and the dorian tune sounds B natural in bar 7 -- a false relation across the barline at every
statement, which the piece checker (one slot only, `piece_checker_chromatic._check_cross_relations`) never reported.
The first is the checker's own rule (`theory.grid_harmony_warrant.pitch_is_licit`, amended L007/L010): the tune's
raised 6th is licit only in a slot that raises the 7th, so the same B natural over a III chord is an
`unwarranted_chromatic` error in the composed piece (partite Dm/1000, bars 15 and 23). Asking the checker's
question here keeps the harmonisation and the gate from disagreeing (L017). An import is untouched.
"""
from fractions import Fraction

from common.domain import HarmonicSlot, Subject
from register.skeleton import key_pos_midi
from theory.grid_harmony import natural_scale_pcs
from theory.grid_harmony_warrant import pitch_is_licit


def keeps_tune_raises(*, subject: Subject, slots: tuple[HarmonicSlot, ...]) -> bool:
    """True when every tune-raised note is licensed in its own slot and no slot within one of it holds that degree's
    natural form as a chord tone."""
    naturals: tuple[int, ...] = natural_scale_pcs(subject.home_key)
    pm = key_pos_midi(subject.home_key)
    onset: Fraction = Fraction(0)
    for degree, level, duration, alteration in zip(subject.degrees, subject.pitch_levels, subject.durations,
                                                   subject.alteration or (0,) * len(subject.degrees)):
        here: int = next(i for i, s in enumerate(slots) if s.start <= onset < s.end)
        onset += duration
        if alteration <= 0:
            continue
        if not pitch_is_licit(pitch=pm(subject.degrees[0] - 1 + level) + alteration, slot=slots[here]):
            return False
        if any(naturals[degree - 1] in slots[j].chord_pcs for j in range(max(here - 1, 0), min(here + 2, len(slots)))):
            return False
    return True
