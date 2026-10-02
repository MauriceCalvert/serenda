"""Stage 1 image minting (`canon.canon_image`, spec section 4): the identity fixture vs
`weave_place.realize_line`, real == tonal at the octave, reverse, scale, tonal inversion,
R016 truncation, and the real-inversion refusal.
"""

from fractions import Fraction

import pytest

from canon.canon_image import images
from common.domain_canon import TransportMap
from weave.weave_line import WeaveLine
from weave.weave_place import realize_line

_LINE = WeaveLine(degrees=(1, 2, 3, 4), durations=(Fraction(1, 4),) * 4,
                  pitch_levels=(0, 1, 2, 3), name="S")


def _m(*, delay=0, scale=1, reverse=False, level=0, inversion=False, axis=1, mode="tonal"):
    return TransportMap(delay=Fraction(delay), scale=Fraction(scale), reverse=reverse,
                        level=level, inversion=inversion, axis=axis, mode=mode)


def _sounds(placed):
    return sorted((p.onset, p.pitch, p.duration) for p in placed)


def check_identity_image_equals_realize_line():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(), voice=0, span=_LINE.total,
                 role="S", body_end=None)
    ref = realize_line(line=_LINE, key="C", seat_octave=5, level=0, voice=0, pace=None,
                       onset=Fraction(0), role="S", prov="S")
    assert _sounds(img) == _sounds(ref)


def check_real_equals_tonal_at_the_octave():
    tonal = images(line=_LINE, key="C", seat_octave=5, m=_m(level=-7, mode="tonal"),
                   voice=0, span=_LINE.total, role="S", body_end=None)
    real = images(line=_LINE, key="C", seat_octave=5, m=_m(level=-7, mode="real"),
                  voice=0, span=_LINE.total, role="S", body_end=None)
    assert [p.pitch for p in tonal] == [p.pitch for p in real]


def check_real_fifth_is_seven_semitones():
    unis = images(line=_LINE, key="C", seat_octave=5, m=_m(level=0, mode="real"), voice=0,
                  span=_LINE.total, role="S", body_end=None)
    fifth = images(line=_LINE, key="C", seat_octave=5, m=_m(level=4, mode="real"), voice=0,
                   span=_LINE.total, role="S", body_end=None)
    assert [b.pitch - a.pitch for a, b in zip(unis, fifth)] == [7, 7, 7, 7]


def check_reverse_retrogrades_in_time():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(reverse=True), voice=0,
                 span=_LINE.total, role="S", body_end=None)
    by_onset = sorted(img, key=lambda p: p.onset)
    # the last generator note (pitch F) now sounds first.
    assert by_onset[0].pitch == 77 and by_onset[-1].pitch == 72


def check_scale_stretches_durations():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(scale=2), voice=0,
                 span=_LINE.total, role="S", body_end=None)
    assert all(p.duration == Fraction(1, 2) for p in img)
    assert sorted(p.onset for p in img) == [Fraction(0), Fraction(1, 2), Fraction(1),
                                            Fraction(3, 2)]


def check_tonal_inversion_mirrors_contour():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(inversion=True), voice=0,
                 span=_LINE.total, role="S", body_end=None)
    # a rising line inverts to a falling one.
    pitches = [p.pitch for p in sorted(img, key=lambda p: p.onset)]
    assert pitches == sorted(pitches, reverse=True)


def check_body_end_truncation():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(), voice=0, span=_LINE.total,
                 role="S", body_end=Fraction(1, 2))
    # notes 0 and 1 start before 1/2; notes 2, 3 are dropped.
    assert len(img) == 2


def check_body_end_shortens_straddling_note():
    img = images(line=_LINE, key="C", seat_octave=5, m=_m(), voice=0, span=_LINE.total,
                 role="S", body_end=Fraction(3, 8))
    last = max(img, key=lambda p: p.onset)
    assert last.onset == Fraction(1, 4) and last.duration == Fraction(1, 8)


def check_real_inversion_refused():
    with pytest.raises(AssertionError):
        images(line=_LINE, key="C", seat_octave=5, m=_m(inversion=True, mode="real"),
               voice=0, span=_LINE.total, role="S", body_end=None)
