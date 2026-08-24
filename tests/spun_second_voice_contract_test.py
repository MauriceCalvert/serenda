"""Falsifiable tests for the SECOND-VOICE CONTRACT the spun span orchestrator drives (A007).

``render_spun_span`` calls one second voice per bar and four families supply one each. The
contract used to be a bare ``Callable[..., ...]`` with the arguments respelled in each
implementation, so when 47446dec widened the call site with ``max_leap`` and missed
``_suspension_support``, every piece routed through that family died at render and nothing in
the tree could see it. The contract is now one frozen ``SecondVoiceRequest``; these tests hold
each implementation to it, and hold the leap ceiling to actually filtering on both held paths.
"""
from dataclasses import MISSING, fields
from fractions import Fraction

from common.domain import Note
from register.skeleton import key_pos_midi
from realizer.spun_dialogue import _make_moving_peer
from realizer.spun_gesture import _strong_beat_support
from realizer.spun_parallel import _parallel_shadow
from realizer.spun_request import SecondVoiceRequest
from realizer.spun_suspension import _suspension_support, spin_bar_suspension

_S: Fraction = Fraction(1, 16)
# A 4/4 slot-weight profile and full density, so the dialogue peer bound below sounds onsets for
# the fully-figured bar the contract check drives.
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
# Every second voice the span orchestrator drives, keyed by the family that supplies it. The
# dialogue peer is a grammar-bound closure; the other three are module functions.
_SECOND_VOICES = {
    "spun_gesture": _strong_beat_support,
    "spun_suspension": _suspension_support,
    "spun_parallel": _parallel_shadow,
    "spun_dialogue": _make_moving_peer(patterns=(tuple(range(16)),), rates=_RATES_44),
}
# A harpsichord actuator's compass and physical leap ceiling (data/instruments/harpsichord.yaml).
_LOW: int = 29
_HIGH: int = 89
_MAX_LEAP: int = 24
# One bar of C major, common time: a 16th figure high (its bar extreme E6 = 88), the second
# voice seated a fourth under it. Each (midi, degree) pair is the diatonic position C major
# spells at that pitch, which the parallel shadow re-derives and asserts on.
_FIG: list[tuple[Fraction, Fraction, int, int]] = [
    (0 * _S, _S, 88, 3), (2 * _S, _S, 91, 5), (4 * _S, _S, 93, 6),
    (8 * _S, _S, 91, 5), (12 * _S, _S, 89, 4)]
_BASE_POS: int = 45
# The second voice's close in the previous bar (the SpunCarry): diatonic position 42 = C major's
# C6 = MIDI 84, well inside the compass and a fourth under the figure's extreme.
_PREV_POS: int = 42
_PREV_MIDI: int = 84


def _request(*, prev_pos: int | None = _PREV_POS) -> SecondVoiceRequest:
    """The request ``render_spun_span`` builds for one bar, filled for the figure above."""
    return SecondVoiceRequest(
        fig_notes=list(_FIG), base_pos=_BASE_POS, fig_is_upper=True,
        bar_start=Fraction(0), bar_end=Fraction(1), metre=(4, 4),
        inst_low=_LOW, inst_high=_HIGH, prev_pos=prev_pos, pos_midi=key_pos_midi("C"),
        raised_pcs=frozenset(), quality_pcs=frozenset(), prev_fig=(), prev_sup=(),
        max_leap=_MAX_LEAP)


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


def check_the_suspension_support_leap_ceiling_actually_filters():
    """The held path of the SUSPENSION family bounds its chord-tone choice by what the actuator can
    physically reach, exactly as spun_gesture's does. The ceiling was threaded into
    ``spin_bar_suspension`` but its REFERENCE PITCH was not, so ``_playable_leaps`` saw
    ``prev_midi=None`` and returned every candidate: the bound was inert on this family.

    The bar below is the seam case the ceiling exists for -- no within-span predecessor, only the
    carry's closing note. Unbounded, the support answers the clearance ranking by jumping to MIDI
    72, a twelfth below where it left off; a 1-semitone ceiling holds it at 84. Falsifiable: a
    ceiling that never reaches ``_playable_leaps`` makes the two runs identical."""
    pos_midi = key_pos_midi("C")
    kw = dict(
        fig_notes=list(_FIG), sup_base_pos=_BASE_POS, fig_is_upper=True,
        strong_onsets=[Fraction(0), Fraction(1, 2)], bar_end=Fraction(1),
        inst_low=_LOW, inst_high=_HIGH, prev_pos=None, pos_midi=pos_midi,
        prev_sup=(Note(pitch=_PREV_MIDI, onset=Fraction(-1, 4), duration=Fraction(1, 4),
                       voice=1, degree=1),))
    bounded, _b = spin_bar_suspension(**kw, max_leap=1)
    free, _f = spin_bar_suspension(**kw, max_leap=None)
    assert bounded != free, (
        "a 1-semitone leap ceiling must change the suspension family's held support -- an "
        "unchanged bar means the ceiling never reached _playable_leaps")
    assert abs(bounded[0][2] - _PREV_MIDI) < abs(free[0][2] - _PREV_MIDI), (
        f"the bounded support must land nearer its predecessor than the unbounded one, got "
        f"{bounded[0][2]} vs {free[0][2]} from {_PREV_MIDI}")
