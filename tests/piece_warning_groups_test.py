"""Published warning reports group overlapping readings without losing evidence."""

from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.piece_warning_groups import group_overlapping_warnings


def check_overlapping_warning_readings_keep_their_reasons() -> None:
    first = PieceFault("exposed_second", Fraction(1), (0, 1), "isolated leap", "warning")
    other = PieceFault("exposed_second_over_sustain", Fraction(1), (0, 1), "held partner", "warning")
    unrelated = PieceFault("exposed_second", Fraction(1), (0, 2), "different pair", "warning")
    error = PieceFault("exposed_second_over_sustain", Fraction(1), (0, 1), "authentic close", "error")
    final = group_overlapping_warnings([first, other, unrelated, error])
    assert len(final) == 3 and unrelated in final and error in final
    combined = next(fault for fault in final if fault not in (unrelated, error))
    assert combined.kind == other.kind
    assert "isolated leap" in combined.detail and "held partner" in combined.detail


def check_simultaneous_parallel_and_beat_octave_share_one_warning() -> None:
    first = PieceFault("parallel_perfect", Fraction(2), (1, 2), "octaves", "warning")
    other = PieceFault("beat_octaves", Fraction(2), (1, 2), "strong beats", "warning")
    combined, = group_overlapping_warnings([first, other])
    assert combined.kind == first.kind and "strong beats" in combined.detail
