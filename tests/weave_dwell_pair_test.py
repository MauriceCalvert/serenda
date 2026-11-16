# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The two-support dwell of a four-part weave (`weave_dwell.dwell_pair`): two parts move, two hold.

The upper support is a dwell as `dwell_note` draws it; the lower is drawn against the attacks AND the upper dwell,
in its lane capped BELOW the upper dwell, a pitch class the chord does not yet sound first -- so the pair fills the
chord and never crosses or unisons.

The FOURTH rule (``fourths``, lane d's ruling): "never" is the N=3 dwell law; "over_bass" (a four-part weave)
admits a fourth against every sounding pitch but the lowest, so over C/C the supports may take G, the fifth.

REJECT halves (E007): a fourth over the BASS stays refused under "over_bass", for a tone above the bass and for a
tone that would itself be the lowest; lanes that leave the lower support no lawful tone under any lawful upper (the pair refuses:
None, never one support alone), and two supports seated on one pitch (never a unison pair).

CLEAR mode (``clear=True``, the four-part march; W-4's rule, `held_clear`): both held tones keep clear of the notes
moving past them, and where no clear lower exists the SECOND support rests -- [upper] alone. REJECT half: no clear
upper is still None (the first support keeps the dwell law's refusal).
"""
from fractions import Fraction

from weave.weave_dwell import dwell_candidates, dwell_note, dwell_pair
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


def check_over_bass_admits_the_fifth_under_an_upper_part() -> None:
    lane = (55, 71)
    assert 67 not in dwell_candidates(key="C", lane=lane, harmony=[72, 48], prev=None), "the N=3 law: G4 is a fourth under C5"
    assert 67 in dwell_candidates(key="C", lane=lane, harmony=[72, 48], prev=None, fourths="over_bass")


def check_over_bass_never_admits_a_fourth_over_the_bass() -> None:
    over = dwell_candidates(key="C", lane=(48, 72), harmony=[72, 55], prev=None, fourths="over_bass")
    assert 60 not in over and 72 not in over, "C is a fourth over the G bass"
    # G3 under G4/C4: an octave under G4, but a fourth under C4 -- and G3 would be the bass.
    under = dwell_candidates(key="C", lane=(50, 59), harmony=[67, 60], prev=None, fourths="over_bass")
    assert 55 not in under, "G3 under C4 would be the bass a fourth under it"


def _run(pitch: int) -> Placed:
    """A quaver moving past the hold in a fifth part (onset a crotchet in), clear of nothing it seconds."""
    return Placed(pitch=pitch, onset=Fraction(1, 4), duration=Fraction(1, 8), voice=5, degree=4, role="CS1",
                  prov="t", local_key="C")


def _clear_pair(lanes: tuple[tuple[int, int], tuple[int, int]], run: Placed, clear: bool) -> list[Placed] | None:
    return dwell_pair(key="C", metre=(4, 4), surface=_attacks() + [run], lanes=lanes, harmony=[72, 48],
                      prevs=(None, None), onset=Fraction(0), duration=_HALF, voices=(1, 2), prov="pair",
                      fourths="over_bass", clear=clear)


def check_clear_mode_rests_the_second_support_where_no_clear_lower_exists() -> None:
    # the lower lane holds only E 52, a second under the moving F 53: unclear, the pair holds it as the dearer
    # tier (an exposed 2nd is a relaxed kind, a cost: plan_execute.md S7.3.4); clear, it rests and A 57 holds alone
    lanes = ((55, 72), (48, 53))
    held = _clear_pair(lanes, _run(53), clear=False)
    assert held is not None and [(p.voice, p.pitch) for p in held] == [(1, 57), (2, 52)], held
    alone = _clear_pair(lanes, _run(53), clear=True)
    assert alone is not None and [(p.voice, p.pitch) for p in alone] == [(1, 57)]


def check_clear_mode_still_refuses_without_a_clear_upper() -> None:
    # the upper lane holds only A 57, a second under the moving B 59 quaver: no clear upper, so None
    assert _clear_pair(((56, 58), (48, 53)), _run(59), clear=True) is None
