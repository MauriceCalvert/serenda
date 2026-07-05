"""Global-contour register trajectory for the melody core (stage 1).

This module owns the planner's per-bar register CONTOUR: the normalised contour
signal (``_contour_signal``) and the per-bar register targets it traces across
the whole piece (``plan_register_trajectory``). Split from ``melody_skeleton`` as
a cohesive group so the frame/goal skeleton keeps the module under the size cap;
the public name is re-exported from ``melody_skeleton`` for callers (A007).
"""

from fractions import Fraction

# Fraction of the realizable band the contour SWINGS (peak deviation from centre).
# The remainder is left for register_offset to shift the centre, so the contour
# knob and the register knob each make a real difference instead of one eating the
# whole band.
_CONTOUR_AMPLITUDE_FRAC: Fraction = Fraction(1, 3)


def _contour_signal(*, contour: str, t: Fraction) -> Fraction:
    """The contour's normalised deviation in [-1, +1] at phrase fraction *t*:
    rising climbs -1->+1, falling descends +1->-1, arch peaks (+1) mid from -1 ends,
    valley troughs (-1) mid from +1 ends."""
    if contour == "rising":
        return 2 * t - 1
    if contour == "falling":
        return 1 - 2 * t
    if contour == "arch":
        return 1 - 2 * abs(2 * t - 1)
    if contour == "valley":
        return 2 * abs(2 * t - 1) - 1
    return Fraction(0)


def plan_register_trajectory(
    *, contour: str, register_offset: int, n: int, lo: int, hi: int,
) -> tuple[int, ...]:
    """The PLANNER's per-bar register targets (MIDI), one per bar of the WHOLE
    piece, tracing its GLOBAL contour within the realizable band [lo, hi]. Set up
    front (in the planner, A005) so each bar's register base follows the piece's
    overall shape instead of being re-pinned to a fixed centre every bar (THAT
    per-bar argmin-to-a-constant was the operator's "return to the norm").

    The contour SWINGS +-amp about a CENTRE; ``register_offset`` shifts the centre
    (clamped so the swing still fits the band). Two seeds therefore differ both in
    shape (contour) AND in height (register) -- the two knobs are independent."""
    band: int = hi - lo
    amp: int = max(1, round(band * _CONTOUR_AMPLITUDE_FRAC))
    mid: int = (lo + hi) // 2
    centre: int = max(lo + amp, min(hi - amp, mid + register_offset))
    out: list[int] = []
    for i in range(n):
        t: Fraction = Fraction(i, n - 1) if n > 1 else Fraction(1, 2)
        out.append(centre + round(amp * _contour_signal(contour=contour, t=t)))
    return tuple(out)
