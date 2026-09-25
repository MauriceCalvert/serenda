"""Falsifiable tests for the SECOND-VOICE CONTRACT the spun span orchestrator drives (A007).

``render_spun_span`` calls one second voice per bar and four families supply one each. The
contract used to be a bare ``Callable[..., ...]`` with the arguments respelled in each
implementation, so a widened call site could reach an implementation that was not widened and
nothing in the tree could see it. The contract is now one frozen ``SecondVoiceRequest``; these
tests hold each implementation to it.
"""
from dataclasses import MISSING, fields
from fractions import Fraction

from common.domain_lane import WindowLane
from register.skeleton import key_pos_midi
from realizer.spun_dialogue import _make_moving_peer
from realizer.spun_gesture import _strong_beat_support
from realizer.spun_leapbass import _leaping_bass
from realizer.spun_parallel import _parallel_shadow
from realizer.spun_request import SecondVoiceRequest
from realizer.spun_suspension import _suspension_support

_S: Fraction = Fraction(1, 16)
# A 4/4 slot-weight profile and full density, so the dialogue peer bound below sounds onsets for
# the fully-figured bar the contract check drives.
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
# A harpsichord actuator's compass (data/instruments/harpsichord.yaml).
_LOW: int = 29
_HIGH: int = 89
# The dialogue peer's walk-voice lane for the one chord window driven below (bar 1, window 0): the peer
# requires one since S1.1a. Its bounds are the compass, so the ranked `in_window` key is constant.
_LANES: dict[tuple[int, int], WindowLane] = {(1, 0): WindowLane(target=76, lo=_LOW, hi=_HIGH, derived=False)}
# Every second voice the span orchestrator drives, keyed by the family that supplies it. The
# dialogue peer is a grammar-bound closure; the other three are module functions.
_SECOND_VOICES = {
    "spun_gesture": _strong_beat_support,
    "spun_suspension": _suspension_support,
    "spun_parallel": _parallel_shadow,
    "spun_dialogue": _make_moving_peer(patterns=(tuple(range(16)),), rates=_RATES_44, lanes=_LANES),
    "spun_leapbass": _leaping_bass,
}
# One bar of C major, common time: a 16th figure high (its bar extreme E6 = 88), the second
# voice seated a fourth under it. Each (midi, degree) pair is the diatonic position C major
# spells at that pitch, which the parallel shadow re-derives and asserts on.
_FIG: list[tuple[Fraction, Fraction, int, int]] = [
    (0 * _S, _S, 88, 3), (2 * _S, _S, 91, 5), (4 * _S, _S, 93, 6),
    (8 * _S, _S, 91, 5), (12 * _S, _S, 89, 4)]
_BASE_POS: int = 45
# The second voice's close in the previous bar (the seam carry): diatonic position 42 = C major's
# C6 = MIDI 84, well inside the compass and a fourth under the figure's extreme.
_PREV_POS: int = 42


def _request(*, prev_pos: int | None = _PREV_POS) -> SecondVoiceRequest:
    """The request ``render_spun_span`` builds for one bar, filled for the figure above."""
    return SecondVoiceRequest(
        fig_notes=list(_FIG), base_pos=_BASE_POS, fig_is_upper=True,
        bar_start=Fraction(0), bar_end=Fraction(1), bar_span=(Fraction(0), Fraction(1)), window_index=0,
        metre=(4, 4),
        inst_low=_LOW, inst_high=_HIGH, prev_pos=prev_pos, pos_midi=key_pos_midi("C"),
        raised_pcs=frozenset(), quality_pcs=frozenset(), chord_pcs=frozenset(), root_pin=None,
        prev_fig=(), prev_sup=())


def check_every_second_voice_accepts_the_orchestrator_request():
    """Each family's second voice takes the SAME request the span orchestrator builds, and returns
    notes plus a threaded position. Falsifiable: this is exactly the call that raised
    ``_suspension_support() got an unexpected keyword argument 'max_leap'`` -- an implementation
    that cannot read a field of the contract fails here, at import-cheap speed, instead of at
    render time inside one genre."""
    req = _request()
    for family, second_voice in _SECOND_VOICES.items():
        notes, last = second_voice(req)
        assert notes, f"{family}'s second voice sounded nothing for a fully-figured bar"
        assert isinstance(last, int), f"{family}'s second voice must thread back a position"


def check_the_contract_carries_no_defaults():
    """Every field of the request is REQUIRED. Falsifiable: a defaulted field would let a future
    call site quietly omit what it knows, which is how a widening half-lands. The orchestrator
    holds all of these values at the moment it calls, so there is nothing for a default to stand
    in for."""
    defaulted: list[str] = [
        f.name for f in fields(SecondVoiceRequest)
        if f.default is not MISSING or f.default_factory is not MISSING]
    assert defaulted == [], (
        f"SecondVoiceRequest fields must all be required, got defaults on {defaulted}")
