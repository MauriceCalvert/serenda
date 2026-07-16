"""Cantabile rhythm plane for the arioso idiom (arioso_prelude.md S4.1).

Replaces the gait's strong-beat-attacking rhythm_plane. Each bar's planner-drawn
class expands deterministically to a duration list (A005: the class is drawn in the
planner, the expansion is a pure table lookup here):

- SUSTAIN -- two half values: the singing substance, held across beats.
- MELISMA -- a sustained onset then a short 16th burst then a quarter: the
  decorative flourish (the fill sprays the head's steps across the burst).
- SIGH    -- a strong-beat appoggiatura (quarter), its step-down resolution
  (quarter), then a held half.

This deliberately drops the strong-beat-attack invariant the gait relies on for
bass consonance -- in the arioso the accompaniment owns consonance, and a value held
across a chord change IS the suspension/appoggiatura ache. The falsifiable
cantabile-shape gate (sustained duration must dominate the burst duration) lives in
the test suite: a busy uniform stream is rejected.
"""

from fractions import Fraction

from common.domain import AriosoPlan, FigurationSpec

# Per-bar duration patterns as fractions of ONE bar (they sum to 1; scaled by the
# bar length at expansion, so the shape is metre-relative). SUSTAIN-led values keep
# the surface cantabile; the melisma's 16th burst is the only sub-quarter currency.
_BAR_PATTERNS: dict[str, tuple[Fraction, ...]] = {
    "sustain": (Fraction(1, 2), Fraction(1, 2)),
    "melisma": (Fraction(1, 2), Fraction(1, 16), Fraction(1, 16),
                Fraction(1, 16), Fraction(1, 16), Fraction(1, 4)),
    "sigh":    (Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)),
}


def arioso_rhythm(
    *, plan: AriosoPlan, span: FigurationSpec, bl: Fraction,
) -> list[list[Fraction]]:
    """One duration cell per bar of the span, from the plan's per-bar class (indexed
    by the ABSOLUTE bar, the AriosoPlan convention). Each cell sums to *bl* (a full
    bar) -- asserted, so a mistyped pattern fails loud rather than shifting the grid."""
    out: list[list[Fraction]] = []
    for i in range(span.bars):
        abs_bar: int = span.start_bar - 1 + i
        cls: str = plan.bar_class[abs_bar]
        assert cls in _BAR_PATTERNS, (
            f"arioso bar class {cls!r} at bar {abs_bar + 1} has no duration pattern; "
            f"extend _BAR_PATTERNS (known: {sorted(_BAR_PATTERNS)})"
        )
        durs: list[Fraction] = [bl * f for f in _BAR_PATTERNS[cls]]
        assert sum(durs) == bl, (
            f"arioso {cls!r} pattern sums to {sum(durs)} not one bar ({bl}); "
            f"fix _BAR_PATTERNS[{cls!r}]"
        )
        out.append(durs)
    return out
