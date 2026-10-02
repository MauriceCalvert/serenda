# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The two-support dwell of a four-part weave (`weave_dwell.dwell_pair`): two parts move, two hold.

The upper support is a dwell as `dwell_note` draws it; the lower is drawn against the attacks AND the upper dwell,
in its lane capped BELOW the upper dwell, a pitch class the chord does not yet sound first -- so the pair fills the
chord and never crosses or unisons.

REJECT halves (E007): lanes that leave the lower support no lawful tone under any lawful upper (the pair refuses:
None, never one support alone), and two supports seated on one pitch (never a unison pair).
"""
from fractions import Fraction

from weave.weave_dwell import dwell_note, dwell_pair
from weave.weave_note import Placed

_HALF = Fraction(1, 2)


def _attacks() -> list[Placed]:
    """C5 in the soprano (part 0) over C3 in the bass (part 3): the moving pair's attacks."""
    return [Placed(pitch=72, onset=Fraction(0), duration=_HALF, voice=0, degree=1, role="S", prov="t", local_key="C"),
            Placed(pitch=48, onset=Fraction(0), duration=_HALF, voice=3, degree=1, role="S", prov="t", local_key="C")]


def _pair(lanes: tuple[tuple[int, int], tuple[int, int]]) -> list[Placed] | None:
    return dwell_pair(key="C", metre=(4, 4), surface=_attacks(), lanes=lanes, harmony=[72, 48], prevs=(None, None),
                      onset=Fraction(0), duration=_HALF, voices=(1, 2), prov="pair")


def check_the_pair_fills_the_chord_upper_over_lower() -> None:
    pair = _pair(((55, 72), (48, 67)))
    assert pair is not None
    upper, lower = pair
    assert (upper.voice, lower.voice) == (1, 2)
    assert upper.pitch > lower.pitch, "the lower support sits under the upper"
    assert len({72 % 12, upper.pitch % 12, lower.pitch % 12}) == 3, "the pair fills the chord: no doubled class"


def check_the_upper_support_is_the_single_dwell_where_it_admits_a_lower() -> None:
    pair = _pair(((55, 72), (44, 56)))
    single = dwell_note(key="C", metre=(4, 4), surface=_attacks(), lane=(55, 72), harmony=[72, 48], prev=None,
                        onset=Fraction(0), duration=_HALF, voice=1, prov="pair.0")
    assert pair is not None and single is not None and pair[0] == single


def check_no_room_under_any_upper_support_refuses_the_pair() -> None:
    assert _pair(((55, 72), (60, 70))) is None


def check_two_supports_on_one_pitch_are_refused() -> None:
    assert _pair(((55, 55), (55, 55))) is None
