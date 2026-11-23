"""The dux's REGISTER BAND -- why a derived voice can never cross its model.

comes(t) = dux(t - distance) + interval, so the two voices cross exactly when the
dux falls further than |interval| below an earlier note of its own. Confining the
dux to a band |interval| semitones WIDE makes that impossible: the band's floor is
its ceiling minus |interval|, which is the highest the comes can ever reach, so
voice 0 is never under voice 1 (L004) by CONSTRUCTION rather than by a check. The
band width IS the canon interval -- geometry co-designed with the lock, not tuned.

The band is seated on the tonic and centred in the window both instruments can
reach: the dux must sit in its own compass AND its shadow an interval below must
sit in the comes' compass. A consort too narrow for both fails here, loudly,
before a note is generated (D013's compass-overlap lesson).
"""

from common.domain import Scoring
from common.domain_canon import CanonLock
from theory.grid_harmony import natural_scale_pcs

_DUX_VOICE: int = 0
_COMES_VOICE: int = 1
_OCTAVE_SEMITONES: int = 12
# Where the NOTIONAL band is seated -- the octave a rehearsal reasons in. Any
# octave does: see notional_band.
_NOTIONAL_FLOOR: int = 60


def notional_band(*, lock: CanonLock, home_key: str) -> tuple[int, int]:
    """A band of the right WIDTH seated on the tonic at a reference octave.

    Feasibility is octave-invariant: a canon band is always tonic-seated and
    |interval| wide, so any two bands for the same lock and key differ by whole
    octaves, and every step of the line builder (ladder indices, the motive
    neighbourhood, interval classes, parallel motion) is unchanged by shifting
    both voices the same whole octaves. So a rehearsal may reason in ANY octave
    and its verdict holds for the seated band -- which is what lets the subject
    draw settle feasibility before the scoring is in hand. The equivalence is
    proved, not assumed: tests/canon_invariant_test.py::check_band_octave_shift."""
    tonic_pc: int = natural_scale_pcs(key=home_key)[0]
    low: int = _NOTIONAL_FLOOR + ((tonic_pc - _NOTIONAL_FLOOR) % _OCTAVE_SEMITONES)
    return low, low + abs(lock.interval_semitones)


def shadow_window(*, scoring: Scoring, lock: CanonLock) -> tuple[int, int]:
    """The pitches the dux can play and the comes can shadow."""
    dux_low, dux_high = scoring.voice_compass()[_DUX_VOICE]
    comes_low, comes_high = scoring.voice_compass()[_COMES_VOICE]
    return max(dux_low, comes_low - lock.interval_semitones), min(dux_high, comes_high - lock.interval_semitones)


def _tonic_floor(*, window_low: int, home_key: str) -> int:
    tonic = natural_scale_pcs(key=home_key)[0]
    return window_low + (tonic - window_low) % _OCTAVE_SEMITONES


def playable_home_keys(*, scoring: Scoring, lock: CanonLock, keys: list[str]) -> list[str]:
    """Keys with a full tonic-seated band inside the common playable window."""
    low, high = shadow_window(scoring=scoring, lock=lock)
    width = abs(lock.interval_semitones)
    return [key for key in keys if _tonic_floor(window_low=low, home_key=key) + width <= high]


def dux_band(*, scoring: Scoring, lock: CanonLock, home_key: str) -> tuple[int, int]:
    """The inclusive (low, high) MIDI band the dux is composed inside."""
    dux_low, dux_high = scoring.voice_compass()[_DUX_VOICE]
    comes_low, comes_high = scoring.voice_compass()[_COMES_VOICE]
    width: int = abs(lock.interval_semitones)
    window_low, window_high = shadow_window(scoring=scoring, lock=lock)
    assert window_high - window_low >= width, (
        f"a canon at {lock.interval_semitones} semitones needs {width} semitones "
        f"of register the DUX can play and the COMES can shadow, but the consort "
        f"leaves only {window_high - window_low} "
        f"(dux compass {dux_low}-{dux_high}, comes compass {comes_low}-{comes_high}). "
        f"Fix the consort or the canon interval; the band may not be narrowed, "
        f"because its width is what stops the derived voice crossing its model."
    )
    centre: int = (window_low + window_high - width) // 2
    band_low: int = _tonic_floor(window_low=centre, home_key=home_key)
    if band_low + width > window_high:
        band_low -= _OCTAVE_SEMITONES
    assert window_low <= band_low and band_low + width <= window_high, (
        f"no tonic-seated {width}-semitone band fits the playable window "
        f"[{window_low}, {window_high}] for home key {home_key}"
    )
    return band_low, band_low + width
