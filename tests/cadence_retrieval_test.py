"""Tests for the corpus final-cadence retrieval (cadence_retrieval).

Every filter ships with an entry it must REJECT: a validator that never fails
proves nothing. The positive draws read the real committed vocabulary
(data/cadences/bach_finals.json) -- the retrieval's contract is over that data.
"""

from fractions import Fraction

import pytest

from cadence import cadence_retrieval as cr

_SIXTEENTH: Fraction = Fraction(1, 16)


def _entry(**over: object) -> dict:
    """A minimal appropriate 4/4-major-running entry; override one field to make
    it inappropriate."""
    base: dict = {
        "mode": "major", "metre": [4, 4], "subdivision": 0.0625,
        "tonic_pc": 0, "final_pc_lo": 0, "final_pc_hi": 0,
        "distinctness": 1.0, "hi_range": 14,
    }
    base.update(over)
    return base


# --- the appropriateness filter, each clause falsified ---------------------


def check_a_fitting_entry_is_appropriate() -> None:
    """POSITIVE: the baseline entry passes every clause."""
    assert cr._appropriate(_entry(), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_mode_rejected() -> None:
    assert not cr._appropriate(_entry(mode="minor"), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_wrong_metre_rejected() -> None:
    assert not cr._appropriate(_entry(metre=[3, 4]), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_too_slow_rejected() -> None:
    """A gesture moving slower than the piece (a quarter-note surface) ruptures a
    running texture -- rejected."""
    assert not cr._appropriate(_entry(subdivision=0.25), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_unrooted_close_rejected() -> None:
    assert not cr._appropriate(_entry(final_pc_lo=7), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_non_octave_top_rejected() -> None:
    """The top voice not landing on the tonic (an inner/third close) is out: the
    invention wants the bare octave."""
    assert not cr._appropriate(_entry(final_pc_hi=4), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_monophonic_slice_rejected() -> None:
    assert not cr._appropriate(_entry(distinctness=0.1), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


def check_plunging_soprano_rejected() -> None:
    """A HI line ranging over three octaves is a thick-texture reduction, not a
    soprano -- rejected."""
    assert not cr._appropriate(_entry(hi_range=40), mode="major", metre=(4, 4), subdivision=_SIXTEENTH)


# --- the draw over the real vocabulary -------------------------------------


def check_draws_a_rooted_octave_major_final() -> None:
    """POSITIVE: a 4/4 major running draw ends BOTH voices on the tonic."""
    final = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=0)
    assert final.bars in (2, 3)
    assert final.hi[-1][2] % 12 == final.source_tonic_pc
    assert final.lo[-1][2] % 12 == final.source_tonic_pc


def check_draw_is_deterministic() -> None:
    """Same brief + variant -> same final (A005)."""
    a = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3)
    b = cr.draw_retrieved_final(mode="major", metre=(4, 4), subdivision=_SIXTEENTH, variant=3)
    assert a.bwv == b.bwv and a.hi == b.hi


def check_no_fitting_final_throws() -> None:
    """No fallback (L030): an unsatisfiable request throws, never degrades."""
    with pytest.raises(AssertionError):
        cr.draw_retrieved_final(mode="major", metre=(5, 4), subdivision=_SIXTEENTH, variant=0)
