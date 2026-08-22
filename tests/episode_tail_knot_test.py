"""Finding #0054 root cause + fix.

An episode rep whose fragment is shorter than its grid extends the grid, and the extension's last
position must be a knot (the solver anchors its DP at both endpoints). The former `_build_knots`
padded it by REPEATING the last skeleton pitch -- a forbidden leader repeat that the strict solo
solve rejected for every transform, throwing the whole piece (the reject #0054 misread as a blind
register seat). Fallback is a sin (L030): the fallback is deleted. The last position now takes a
directional final -- for a same-key extension, `chord_resolving_tail` resolves it onto a CHORD TONE
of its slot (the corpus fortspinnung endpoint), never a repeat.

Falsifiable: reinstating the `pitch_levels[-1]` fallback makes _build_knots fabricate a repeat
instead of raising (first check fails); a chord_resolving_tail returning the last degree (a repeat)
or a non-chord tone fails the last check.
"""

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from episode.render_knots_build import _build_knots
from episode.render_knots_context import chord_resolving_tail
from episode.rhythm_transform import TransformedGrid


def _extended_grid() -> TransformedGrid:
    """Three positions; only the first two are skeleton knots. The third extends past a 2-note
    skeleton, so without a directional final a tail would have to be fabricated."""
    return TransformedGrid(
        positions=(
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
        ),
        knot_mask=(True, True, False),
        transform_name="original",
    )


def check_build_knots_throws_instead_of_fabricating_a_repeat_tail() -> None:
    """An extended grid with no directional final must ASSERT -- the deleted fallback repeated the
    last skeleton pitch. This is the fixture the guard MUST reject."""
    with pytest.raises(AssertionError, match="illegal fallback"):
        _build_knots(degrees=(5, 4), pitch_levels=(0, -1), grid=_extended_grid())


def check_build_knots_accepts_a_directional_final() -> None:
    """With a real (non-repeating) final the last position is a knot on that pitch, no throw."""
    knots = _build_knots(
        degrees=(5, 4), pitch_levels=(0, -1), grid=_extended_grid(),
        final_degree=3, final_pl=-2,
    )
    assert knots[-1].onset == Fraction(1, 2)
    assert (knots[-1].degree, knots[-1].pitch_level) == (3, -2)


def _c_major_grid() -> HarmonicGrid:
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=Fraction(4), local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


def check_chord_resolving_tail_lands_on_a_chord_tone_never_a_repeat() -> None:
    """The tail resolves onto an actual chord tone of its slot (I of C = degrees 1/3/5, never the
    spurious leading-tone degree 7) and never repeats the last degree; the pitch-level step equals
    the diatonic-degree step."""
    grid = _c_major_grid()
    for last_degree, last_pl in ((1, 0), (3, 2), (5, 4), (2, 1), (4, 3), (7, 6)):
        deg, pl = chord_resolving_tail(
            harmonic_grid=grid, onset=Fraction(0), frame_key="C",
            last_degree=last_degree, last_pl=last_pl,
        )
        assert deg in {1, 3, 5}, f"tail degree {deg} is not a chord tone of I in C"
        assert deg != last_degree, f"tail repeats the last degree {last_degree}"
        assert deg == ((last_degree - 1 + (pl - last_pl)) % 7) + 1
