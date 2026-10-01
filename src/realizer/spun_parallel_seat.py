"""The parallel SHADOW's seat geometry (`realizer.spun_parallel`, the spun_parallel family): the window's seam shift and
the per-note seat into compass and onto the shadow's own side of its figure note. Moved out of `spun_parallel` at stage
BR.1 (the BR design's S5.4, S9) so the family's window step could take its phrase-breath reads
(`realizer.spun_parallel_breath`) within M008; the geometry is unchanged.
"""
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from register.skeleton import PosMidi

# The whole diatonic octaves a window's shadow may shift to join the line it continues.
_SEAM_OCTAVES: tuple[int, ...] = (-2, -1, 0, 1, 2)


def seam_shift(
    *, first_pos: int, prev_pos: "int | None", prev_midi: "int | None",
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """Whole DIATONIC OCTAVES to shift this bar's whole shadow so it continues the line it is
    joining, rather than landing wherever the figure happens to be.

    The shadow does not choose a pitch -- it tracks the figure at a locked 6th -- so it carried no
    voice-leading state at all, and at a SPAN SEAM its first note started from the new span's
    figure with no reference to the previous span's close. Measured: four of eighteen sweep pieces
    leapt 25-26 semitones into a `spun_parallel` span -- a jagged register discontinuity. The shift
    joins the shadow to the nearest octave of the line it continues. The shift is chosen ONCE per
    bar and applied to every note in it, so the shadow's contour
    inside the bar is untouched -- it follows the figure exactly as before, an octave elsewhere.

    Reference point: the previous shadow note within the span, else the previous SPAN's closing
    second-voice note (the seam carry, finding 0177). With neither -- the piece's first shadow bar
    -- there is nothing to join and the shift is zero."""
    anchor: "int | None" = (
        pos_midi(prev_pos) if prev_pos is not None else prev_midi)
    if anchor is None:
        return 0
    best: int = 0
    for octaves in _SEAM_OCTAVES:
        m: int = pos_midi(first_pos + DIATONIC_DEGREE_COUNT * octaves)
        if m < inst_low or m > inst_high:
            continue
        if abs(m - anchor) < abs(pos_midi(first_pos + DIATONIC_DEGREE_COUNT * best) - anchor):
            best = octaves
    return best


def seat_shadow(
    *, pos: int, fig_midi: int, fig_is_upper: bool, inst_low: int, ceiling: int,
    pos_midi: PosMidi,
) -> int:
    """Re-octave the shadow position into compass, then onto its own SIDE of the concurrent figure
    note (L004). The per-bar seam shift is an octave count applied to every note, so where the
    figure DROPS it can flip the 6th-below into a 3rd-ABOVE and cross (Bb/22 b22: shadow F4 over
    soprano D4). The interval class (6th <-> 3rd) is preserved; a note already in compass and
    on-side is untouched, so the seam shift stands wherever it already sits right."""
    octave: int = DIATONIC_DEGREE_COUNT
    while pos_midi(pos) < inst_low:                     # up into compass
        pos += octave
    while pos_midi(pos) > ceiling:                       # down into compass
        pos -= octave
    while fig_is_upper and pos_midi(pos) >= fig_midi and pos_midi(pos - octave) >= inst_low:
        pos -= octave                                    # shadow below the figure it leads high
    while not fig_is_upper and pos_midi(pos) <= fig_midi and pos_midi(pos + octave) <= ceiling:
        pos += octave                                    # shadow above the figure it leads low
    return pos
