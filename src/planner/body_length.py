"""The completion contract: the body ends ON the tonic chord of the home key (S4.5).

`planner_authority.md` S2 -- not merely IN the home key. Ending in the key is a key
statement; the close engine needs a chord statement. Landing buys the seam outright: the
handover is then always tonic-to-something, so a retrogression across it is impossible by
construction and only voice leading remains to check.

A failure here is a PLANNER DEFECT and aborts (D015: unrecoverable state, not a musical
fault -- a musical fault is logged and generation continues).

DORMANT BY DESIGN (noted 2026-09-15): nothing calls this. Under the retrieved Bach close the body
deliberately ends on the dominant preparation (`_apply_dominant_prep` stamps V/V -> V before a
final that is not self-prepared), so this contract would refuse every piece. It belongs to the
unbuilt 3-bar lead-in engine (unified_close.md S3.3, the S4.5 bullet): wire it with that engine.
"""
from fractions import Fraction

from common.constants import HARMONIC_FUNCTION_TONIC
from common.domain import HarmonicGrid, HarmonicSlot
from planner.key_planner import tonic_midi_class


def assert_body_lands_on_tonic(*, grid: HarmonicGrid, body_bars: int,
                               bar_length: Fraction, home_key: str) -> None:
    """Hold the body's last harmonic slot to the home tonic, in key, function and root."""
    end: Fraction = body_bars * bar_length
    reaching = [s for s in grid.slots if s.start < end]
    assert reaching, (
        f"the harmonic grid has no slot starting before the body's end ({end} WN, "
        f"{body_bars} bars of {bar_length}); the body has no harmony to land on")
    last: HarmonicSlot = max(reaching, key=lambda s: s.start)
    assert last.local_key == home_key, (
        f"the body's last slot is in {last.local_key}, not the home key {home_key}; the "
        f"close engine takes the handover from the home tonic")
    assert last.function == HARMONIC_FUNCTION_TONIC, (
        f"the body's last slot in {home_key} has function {last.function!r}, not "
        f"{HARMONIC_FUNCTION_TONIC!r}; ending in the key is a key statement, and the close needs "
        f"a chord statement")
    expected: int = tonic_midi_class(key=home_key)
    assert last.root_pc == expected, (
        f"the body's last slot has root pitch class {last.root_pc}, not {home_key}'s "
        f"tonic {expected}")
