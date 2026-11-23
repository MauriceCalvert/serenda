"""Plan the additional supporting line from the ground's own harmony."""

from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import Line
from common.domain_instrument import Instrument
from common.domain_model_parts import PITCH_CLASSES


def support_line(*, event: tuple[Fraction, Fraction, int], upper: Line, inner: Line,
                 slot: HarmonicSlot, instrument: Instrument, answer: tuple[Fraction, Fraction, int],
                 closing: bool) -> Line:
    """Prefer a missing chord member below the moving lines, within the player's compass."""
    onset, duration, bass = event
    sounding = [pitch for line in (upper, inner) for _, _, pitch in line]
    if not closing:
        onset, duration, _ = answer
    used = {pitch % PITCH_CLASSES for pitch in (bass, *sounding)}  # lawcheck: L028 chord pitch classes
    candidates = [pitch for pitch in range(instrument.sounding_low, instrument.sounding_high + 1)
                  if instrument.in_range(pitch=pitch)
                  and pitch % PITCH_CLASSES in slot.chord_pcs]  # lawcheck: L028 chord pitch classes
    assert candidates, f"{instrument.name} cannot support the ground harmony at {onset}"
    boundary = min(sounding)
    seat = min(candidates, key=lambda pitch: (
        pitch in sounding or pitch == bass, pitch <= bass or pitch >= boundary,
        pitch % PITCH_CLASSES in used, abs(2 * pitch - bass - boundary),  # lawcheck: L028 chord pitch classes
    ))
    return ((onset, duration, seat),)
