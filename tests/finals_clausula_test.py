"""Tests for `cadence.finals_clausula` -- is a two-line Bach final a V-I in its own two lines?

The gate states a corpus fact (18 of Bach's 19 two-voice inventions and duetti step the bass from the
dominant root to the tonic) and exists because the landing frame drops the inner voices: duetto D/37
drew BWV 604, whose stamped pair is a chorale tune's held tonic over a pedal climbing vi-vii-I. Every
bass it must accept ships beside the basses it must REJECT, and the walk is checked on the real
committed vocabulary.
"""
from fractions import Fraction

import pytest

from cadence import cadence_retrieval as cr
from cadence.finals_clausula import states_authentic_bass, tonic_triad_pcs
from composition_model import MODELS
from composition_model.base import CompositionModel
from composition_model.imitative import ImitativeModel

_SIXTEENTH: Fraction = Fraction(1, 16)
_C: int = 0
_G: int = 7
_A: int = 9


def _bass(*midis: int) -> tuple:
    """A bass line of (onset, dur, midi) sixteenths -- only the pitches and their order matter."""
    return tuple((Fraction(i, 16), _SIXTEENTH, m) for i, m in enumerate(midis))


# ---- the gate, on the basses it must accept and the ones it must refuse --------------------------------------

def check_the_octave_drop_onto_the_tonic_is_authentic() -> None:
    """BWV 772's close: D-F-G | G-C, the dominant dropping an octave and stepping to the root."""
    assert states_authentic_bass(_bass(50, 53, 55, 43, 36), tonic_pc=_C, mode="major")


def check_a_tonic_arpeggiated_after_the_arrival_is_still_authentic() -> None:
    """BWV 819's close: 3 2 1 5 5 1 | 5 3 1 -- the V-I sits INSIDE the trailing tonic-triad run, not at its
    start; reading only the last note before the final would refuse it."""
    assert states_authentic_bass(_bass(52, 50, 48, 55, 43, 48, 43, 40, 36), tonic_pc=_C, mode="major")


def check_a_minor_v_i_with_a_picardy_third_is_authentic() -> None:
    """A minor: E-A then the raised C-sharp -- the Picardy third is inside the tonic triad."""
    assert states_authentic_bass(_bass(40, 45, 49), tonic_pc=_A, mode="minor")


def check_the_leading_tone_bass_is_refused() -> None:
    """MUST REJECT: BWV 604's pedal, in G -- C-D-E-E-E-F#-G. The last dominant (D) goes to E, and the tonic
    is reached by the leading tone: no V-I in the two lines (duetto D/37's close, blind Bob's worst fault)."""
    assert not states_authentic_bass(_bass(48, 38, 40, 52, 40, 42, 43), tonic_pc=_G, mode="major")


@pytest.mark.parametrize("midis", [(36,), (36, 36)], ids=["held tonic", "re-struck tonic"])
def check_a_tonic_pedal_is_refused(midis: tuple[int, ...]) -> None:
    """MUST REJECT: an organ prelude's tonic pedal (BWV 531, 536, 541) -- the reduction's bass never moves."""
    assert not states_authentic_bass(_bass(*midis), tonic_pc=_C, mode="major")


@pytest.mark.parametrize("approach, name", [(41, "subdominant"), (38, "supertonic"), (47, "leading tone")])
def check_a_tonic_reached_from_anything_but_the_dominant_root_is_refused(approach: int, name: str) -> None:
    """MUST REJECT: F-C (plagal), D-C, B-C -- each a way onto the tonic that is not the root-position V-I."""
    assert not states_authentic_bass(_bass(approach, 36), tonic_pc=_C, mode="major"), name


def check_a_dominant_that_does_not_step_to_the_root_is_refused() -> None:
    """MUST REJECT: G-E-C -- the dominant root is there, but the bass falls through the third (a tonic
    arpeggio), so the region never makes the step."""
    assert not states_authentic_bass(_bass(43, 40, 36), tonic_pc=_C, mode="major")


def check_a_minor_subdominant_approach_is_refused() -> None:
    assert not states_authentic_bass(_bass(38, 33), tonic_pc=_A, mode="minor")


def check_an_unknown_mode_is_refused() -> None:
    with pytest.raises(AssertionError, match="mode must be one of"):
        tonic_triad_pcs("dorian")


# ---- the walk, on the real vocabulary -----------------------------------------------------------------------

def _walk(*, mode: str, authentic_frame: bool) -> list:
    return list(cr.outer_frame_finals(mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=0,
                                      authentic_frame=authentic_frame, widened=False))


@pytest.mark.parametrize("mode", ["major", "minor"])
def check_the_authentic_walk_is_the_plain_walk_less_every_frame_with_no_v_i(mode: str) -> None:
    """At the imitative Form's own request (4/4, a 16th surface): the gated walk keeps exactly the plain
    walk's finals whose bass makes the step, in the same order -- nothing added, nothing else lost -- and
    the plain walk does hold frames it refuses, so the gate is not vacuous here."""
    plain = _walk(mode=mode, authentic_frame=False)
    gated = _walk(mode=mode, authentic_frame=True)
    kept = [f for f in plain if states_authentic_bass(f.lines[1], tonic_pc=f.source_tonic_pc, mode=mode)]
    assert gated == kept
    assert len(gated) < len(plain), f"no {mode} 4/4 frame is refused -- the gate is vacuous at this request"
    assert gated, f"the gate refuses every {mode} 4/4 frame -- the imitative Form could not close"


def check_bwv_604_is_walked_past() -> None:
    """The final duetto D/37 and A/1005 drew: in the plain walk, never in the authentic one."""
    assert "604" in {str(f.bwv) for f in _walk(mode="major", authentic_frame=False)}
    assert "604" not in {str(f.bwv) for f in _walk(mode="major", authentic_frame=True)}


# ---- which Forms ask ----------------------------------------------------------------------------------------

def check_only_the_imitative_form_asks_for_the_authentic_frame() -> None:
    """The operator's 2026-09-29 scope, at the Form (M010: never a genre name): the imitative Form -- the
    invention and the duetto -- asks; every other Form says no. MUST REJECT a widened scope: the two canon
    Forms inherit the imitative one, so each has to say no itself, and a prelude may close over a pedal."""
    asking: set[str] = {name for name, model in MODELS.items() if model.final_frame_authentic()}
    assert asking == {ImitativeModel.name}, sorted(asking)


def check_every_form_states_its_frame() -> None:
    """L031: the policy has no default -- a Form that omitted it could not be instantiated, so 'nobody said'
    can never read as 'off'."""
    assert getattr(CompositionModel.final_frame_authentic, "__isabstractmethod__", False)
    assert all(isinstance(model.final_frame_authentic(), bool) for model in MODELS.values())
