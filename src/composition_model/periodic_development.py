"""The periodic model's Fortspinnung development-span marker (I1).

Extracted from periodic.py so both modules stay under the M008 module cap;
periodic.py imports `_mark_development_span` back. The binary second-half BODY
span becomes a DEVELOPMENT: the gait melody spun down in sequence with a
solver-voiced counterpoint (render_gait_development), instead of a restated
tune. A surface relation realised in the DANCE's tongue (genre_pluralism.md
S6) -- the spine, cadences and time-governor are untouched; only that span's
surface changes.
"""

from dataclasses import replace

from common.domain import FigurationSpec

# A body span must be at least this long to host a real spun-out sequence; a
# shorter one simply restates (no development). Module-private (only the
# development-span marker reads it), so it lives here at minimal scope.
_FORTSPINNUNG_MIN_SPAN_BARS: int = 2


def _mark_development_span(
    *, figurations: list[FigurationSpec], total_bars: int,
) -> list[FigurationSpec]:
    """Mark the binary second-half body span (the latest span after the
    midpoint, long enough to spin) as the development, via `melody_develops`;
    render_body then renders it with render_gait_development instead of
    render_gait. Deterministic (no RNG): the choice is a function of geometry.
    If no span qualifies (a short dance), nothing is marked and the piece is the
    pre-I1 minuet -- a placement decision, not a degraded fallback."""
    midpoint: int = total_bars // 2
    candidates: list[FigurationSpec] = [
        fg for fg in figurations
        if fg.start_bar > midpoint and fg.bars >= _FORTSPINNUNG_MIN_SPAN_BARS
    ]
    if not candidates:
        return figurations
    dev_span: FigurationSpec = max(candidates, key=lambda f: f.start_bar)
    return [replace(fg, melody_develops=(fg is dev_span)) for fg in figurations]
