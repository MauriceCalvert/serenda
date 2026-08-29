# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Falsifiers for the triple certifier (counterpoint.certify.certify_triple, design S8 sec 4.3).

A real octave-invertible reference triple is ADMITTED and every octave-rearrangement of it
seats on the keyboard (the F7 register-overflow fixed at source by the per-clef seat, sec 8c.1).
A triple whose third line duplicates the subject runs in parallel octaves on the S x CS2 pair,
so that pair is NOT octave-invertible and the triple is REFUSED -- a rejection the certifier
cannot be allowed to miss. The per-clef seat spreads a same-register stack across bass/mid/
treble without ever pushing the top line into the attic.
"""
import dataclasses
from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from counterpoint.certify import TRIPLE_PAIRS, certify_triple, triple_lines
from theory.stack_seat import seat_triple, stack_octave_shifts

_METRE: tuple[int, int] = (4, 4)
_ALL_ORDERS = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))


def _dur(ss: tuple[str, ...]) -> list[Fraction]:
    return [Fraction(s) for s in ss]


def _prize01() -> GeneratedSubjectPair:
    """The committed minor reference triple (data/counterpoint/subjects/cs2_reference/
    prize01_minor_s522.yaml) -- a real, ear-approved octave-invertible S + CS1 + CS2."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        subject_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                                "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        subject_pitch_levels=[0, -4, -3, -5, -2, -1, 0, -1, -2, -3, -2, -1, 0],
        answer_degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
        answer_durations=_dur(("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                               "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")),
        answer_type="real",
        cs1_degrees=[1, 2, 3, 5, 6, 5, 6, 7, 6, 5],
        cs1_durations=_dur(("1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8")),
        cs1_pitch_levels=[0, 1, 2, 4, 5, 4, 5, 6, 5, 4],
        cs2_degrees=[3, 2, 1, 7, 6, 7, 1, 2, 1, 7],
        cs2_durations=_dur(("1/16", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8", "1/8", "1/16", "1/8")),
        cs2_pitch_levels=[0, -1, -2, -3, -4, -3, -2, -1, -2, -3],
        zones=SubjectZones(kopfmotiv_end=5, fortspinnung_end=9, kadenz_end=13, codetta_end=None),
        home_key="Am", metre=_METRE,
    )


def check_reference_triple_is_admitted() -> None:
    """The reference is admitted: every pair octave-invertible AND the home tessitura clean."""
    cert = certify_triple(_prize01(), key="Am", metre=_METRE)
    assert cert.admitted, cert
    assert all(8 in cert.profiles[p].distances for p in TRIPLE_PAIRS), cert.profiles
    assert (0, 1, 2) in cert.clean_orders, cert.clean_orders


def check_reference_triple_seats_on_the_keyboard() -> None:
    """Every octave-rearrangement of the reference seats inside the keyboard compass -- the
    F7 overflow (a permutation reaching F7, MIDI 101) is fixed at source by the per-clef seat."""
    p = _prize01()
    for order in _ALL_ORDERS:
        pitches = [n.pitch for n in seat_triple(lines=triple_lines(p), order=order, key="Am", metre=_METRE)]
        assert 36 <= min(pitches) and max(pitches) <= 96, (order, min(pitches), max(pitches))


def check_subject_duplicated_as_cs2_is_refused() -> None:
    """CS2 == the subject: the S x CS2 pair runs in parallel octaves, so it is NOT
    octave-invertible and the triple is refused, whatever any other pair certifies."""
    p = _prize01()
    dup = dataclasses.replace(
        p, cs2_degrees=list(p.subject_degrees), cs2_durations=list(p.subject_durations),
        cs2_pitch_levels=list(p.subject_pitch_levels))
    cert = certify_triple(dup, key="Am", metre=_METRE)
    assert not cert.admitted, cert
    assert 8 not in cert.profiles[(0, 2)].distances, cert.profiles


def check_per_clef_seat_spreads_a_same_register_stack() -> None:
    """Three lines written in the SAME (high) register are seated apart onto bass/mid/treble,
    the top anchored near the treble -- never pushed into the attic (the bottom-up seat that
    stacked them all toward the treble reached MIDI 108 here; the per-clef seat tops out low)."""
    pitches = {0: [85], 1: [84], 2: [83]}
    shifts = stack_octave_shifts(pitches_by_key=pitches)
    seated = {k: pitches[k][0] + shifts[k] for k in pitches}
    assert max(seated.values()) <= 84, seated             # top stays out of the attic
    assert len(set(seated.values())) == 3, seated         # spread across three registers
    assert min(seated.values()) >= 40, seated             # bottom stays off the floor
