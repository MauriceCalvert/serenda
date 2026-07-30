"""The COMPOSITION duration vocabulary -- the note values L006 permits in output.

Composition side only. The corpus-side duration work lives entirely inside
``src/corpus/`` (requantisation_spec 5.1 Decision, 5.2b) and never enters ``src/``:
the two vocabularies are held apart by TREE SEPARATION, not by naming (D5), so no
future editor can reach both from one import. Nothing corpus-shaped belongs here.

Hoisted 2026-07-27 (finding #0195) from ``theory.sg_constants_tables``, which now
re-exports it, and from ``planner.thematic_transform``, whose rival ten-value list
additionally admitted 1/32, 3/32, 3/4 and 1/1 and SNAPPED durations onto them. The
operator ruled (2026-07-27) that the planner narrows to this set rather than L006
widening; the thematic transforms now guard against leaving it instead of snapping
back into it.
"""
from fractions import Fraction

# Every duration reaching a Note must be a member of this set (L006). The floor is
# the 1/16 composed grid, which ``output.score_source`` asserts on the way to the
# writers -- 32nd-level speed is ornament-sign / humanisation territory, past the
# engraving boundary, and is never composed. The ceiling is the minim: a longer
# note reaches the score only as a cadential broadening, and those are declared
# separately as CADENCE_BROADENING_DURATIONS (constants_notation), which names
# itself an addition ON TOP OF this set rather than widening it.
VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(1, 2),   # minim
    Fraction(3, 8),   # dotted crotchet
    Fraction(1, 4),   # crotchet
    Fraction(3, 16),  # dotted quaver
    Fraction(1, 8),   # quaver
    Fraction(1, 16),  # semiquaver
})
