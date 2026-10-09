# Duration convention: whole-note units.

"""A four-part stretto's supports HOLD for the span only while consonant through it (weave.weave_stretto_hold;
toccata_implement.md S4l): a hold the subjects' second half-bar note would clash with is re-struck at the half bar,
each half drawn against its own attack; a hold consonant throughout is kept whole. REJECT half (E007): with no lawful
tone in the lanes there is no hold."""
from fractions import Fraction as F

from weave.weave_dwell import consonant
from weave.weave_note import Placed
from weave.weave_stretto_hold import stretto_hold

_LANES = ((60, 74), (48, 60))


def _subject(pitches: list[int], voice: int) -> list[Placed]:
    return [Placed(pitch=m, onset=F(i, 2), duration=F(1, 2), voice=voice, degree=1, role="S", prov="t",
                   local_key="Dm") for i, m in enumerate(pitches)]


def _hold(bass: list[int], top: list[int], lanes=_LANES) -> list[Placed] | None:
    subjects = _subject(bass, 3) + _subject(top, 0)
    return stretto_hold(key="Dm", metre=(4, 4), subjects=subjects, lanes=lanes, harmony=[top[0], bass[0]],
                        prevs=(None, None), onset=F(0), duration=F(1), voices=(1, 2), prov="t")


def check_a_hold_consonant_through_the_span_is_kept_whole() -> None:
    held = _hold([50, 50], [74, 74])                       # D3 / D5 both halves
    assert held is not None and len(held) == 2 and all(h.duration == F(1) for h in held)


def check_a_hold_the_second_half_clashes_with_is_restruck() -> None:
    held = _hold([50, 52], [74, 72])                       # D then E under D then C: no tone fits both halves
    assert held is not None and len(held) == 4 and all(h.duration == F(1, 2) for h in held)
    for h in held:
        under = [50, 74] if h.onset == 0 else [52, 72]
        assert consonant(h.pitch, under, "over_bass"), f"{h.pitch} against {under}"


def check_no_lawful_tone_is_no_hold() -> None:
    """REJECT: lanes that hold no tone at all."""
    assert _hold([50, 52], [74, 72], lanes=((61, 61), (49, 49))) is None
