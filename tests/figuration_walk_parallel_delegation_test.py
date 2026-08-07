"""Falsifiable guard for #0087: the figuration walking-bass parallel-perfect
seam test (`_walk_parallel`) must agree with the single MIDI-domain authority
(`checker.piece_checker.is_parallel_perfect_pair`) across the whole interval
space, never by coincidence.

The defect #0087 closes is a forked re-implementation: `_walk_parallel` used
to re-type the perfect-class predicate inline (`(0, 7)`), so a change at the
authority would silently NOT propagate. After the fix `_walk_parallel`
delegates. This guard fails if anyone reintroduces a divergent inline
predicate (e.g. a re-typed `(0, 7)` or a flipped direction rule) that no
longer matches the authority.

The check spans the entire 4-tuple interval space (including upper-below-lower
verticals the figuration never actually emits), because a re-typed inline
literal would diverge precisely on those off-nominal tuples — that is the
divergence this guard exists to catch.
"""

from checker.piece_checker import is_parallel_perfect_pair
from figuration.figuration_walk_line import _walk_parallel


def check_walk_parallel_matches_authority_across_interval_space() -> None:
    """`_walk_parallel(prev_bass, prev_fig, this_bass, this_fig)` is the same
    predicate as `is_parallel_perfect_pair(a1=prev_fig, b1=prev_bass,
    a2=this_fig, b2=this_bass)` for every combination over a two-octave window
    (the figure and bass move within one MIDI octave of each other)."""
    lo: int = 48
    hi: int = 72
    checked: int = 0
    for prev_bass in range(lo, hi + 1):
        for prev_fig in range(lo, hi + 1):
            for this_bass in range(lo, hi + 1):
                for this_fig in range(lo, hi + 1):
                    walk: bool = _walk_parallel(
                        prev_bass, prev_fig, this_bass, this_fig,
                    )
                    authority: bool = is_parallel_perfect_pair(
                        a1=prev_fig, b1=prev_bass,
                        a2=this_fig, b2=this_bass,
                    )
                    assert walk == authority, (
                        "_walk_parallel diverged from is_parallel_perfect_pair "
                        f"at (prev_bass={prev_bass}, prev_fig={prev_fig}, "
                        f"this_bass={this_bass}, this_fig={this_fig}): "
                        f"_walk_parallel={walk} authority={authority}. The "
                        "figuration seam test must DELEGATE to the checker "
                        "authority (#0087), not re-type the perfect-class "
                        "predicate inline."
                    )
                    checked += 1
    assert checked > 0, "interval-space sweep ran zero comparisons"


def check_walk_parallel_detects_an_open_fifth_parallel() -> None:
    """A positive control: two voices a fifth apart both rising a step is a
    parallel perfect (so the guard above is not vacuously satisfied by a
    predicate that always returns False)."""
    # bass C4(60)->D4(62), figure G4(67)->A4(69): parallel fifths, both rise.
    assert _walk_parallel(60, 67, 62, 69) is True
    # Contrary motion into a fifth (bass falls, figure rises) is NOT a D013
    # parallel: bass C4(60)->B3(59), figure G4(67)->D5(74) lands a fifth but
    # moves oppositely.
    assert _walk_parallel(60, 67, 59, 74) is False
    # Oblique (bass static) is not a parallel.
    assert _walk_parallel(60, 67, 60, 67) is False
