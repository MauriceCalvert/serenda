"""theory.statement_span -- how long one episode statement occupies.

The episode planner sizes its repetitions by it, the renderer advances each certified repetition
by it, and the device attestation (`checker.device_attest_recover`) recovers every repetition's
window from it. The checker may not import the planner (A009), so the rule lives here, once,
rather than being restated beside the gate that reads it.
"""
from fractions import Fraction


def statement_span(*, total_duration: Fraction, metre: tuple[int, int]) -> Fraction:
    """A skeleton's duration rounded UP to the next beat, so repetition boundaries fall on beats,
    never between them. The beat is the metre's denominator unit."""
    assert total_duration > 0, f"statement_span: a statement of duration {total_duration} is empty"
    beat: Fraction = Fraction(1, metre[1])
    remainder: Fraction = total_duration % beat
    if remainder == Fraction(0):
        return total_duration
    return total_duration + (beat - remainder)
