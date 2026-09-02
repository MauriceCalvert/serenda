"""Stage 1 map algebra (`canon.canon_map`, spec section 3): image_time, image_position,
compose. Crossing-class fixtures live in `canon_spec_test.py`.
"""

from fractions import Fraction

from canon.canon_map import compose, image_position, image_time
from common.domain_canon import TransportMap


def _m(*, delay=0, scale=1, reverse=False, level=0, inversion=False, axis=1, mode="tonal"):
    return TransportMap(delay=Fraction(delay), scale=Fraction(scale), reverse=reverse,
                        level=level, inversion=inversion, axis=axis, mode=mode)


def check_image_time_delays_and_scales():
    assert image_time(m=_m(delay=1, scale=2), onset=Fraction(1, 2), duration=Fraction(1, 4),
                      span=Fraction(2)) == (Fraction(2), Fraction(1, 2))


def check_image_time_reverse_twice_is_identity():
    r = _m(reverse=True)
    t1 = image_time(m=r, onset=Fraction(1, 4), duration=Fraction(1, 4), span=Fraction(1))
    t2 = image_time(m=r, onset=t1[0], duration=t1[1], span=Fraction(1))
    assert t2 == (Fraction(1, 4), Fraction(1, 4))


def check_image_position_shifts_and_mirrors():
    assert image_position(m=_m(level=4), pos=3) == 7
    assert image_position(m=_m(level=0, inversion=True), pos=3) == -3   # axis 1: mirror about 0
    assert image_position(m=_m(level=2, inversion=True, axis=3), pos=1) == 2 + (2 * 2 - 1)


def check_compose_is_associative():
    a = _m(delay=1, scale=2, level=3)
    b = _m(delay="1/2", scale=1, level=-2, inversion=True, mode="real")
    c = _m(scale=3, reverse=True, level=1)
    left = compose(outer=a, inner=compose(outer=b, inner=c))
    right = compose(outer=compose(outer=a, inner=b), inner=c)
    assert left == right


def check_compose_real_iff_either_real():
    assert compose(outer=_m(mode="real"), inner=_m()).mode == "real"
    assert compose(outer=_m(), inner=_m(mode="real")).mode == "real"
    assert compose(outer=_m(), inner=_m()).mode == "tonal"


def check_compose_inversions_cancel():
    both = compose(outer=_m(inversion=True), inner=_m(inversion=True))
    assert not both.inversion
    one = compose(outer=_m(inversion=True), inner=_m())
    assert one.inversion


def check_compose_delay_scale_exact():
    c = compose(outer=_m(delay=1, scale=2), inner=_m(delay="3/4", scale="1/2"))
    assert c.delay == Fraction(5, 2) and c.scale == Fraction(1)
