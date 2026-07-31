"""The seam reseat's feasible shift set is SINGLE-SIGNED (#0173).

This is the invariant that makes a crossing-aware `seam_octave_shift` vacuous, so it is
pinned rather than left as an argument in a closed finding. If it ever breaks, the
wontfix reasoning breaks with it and #0173 must be reopened -- which is exactly what this
check exists to announce.

The reseat only fires when `|d| > max_leap` (`d = pitches[0] - prev_pitch`). For a
positive and a negative shift to be feasible at once you would need `|d + 12k| <= max_leap`
on both sides, i.e. `|d| <= max_leap - 12`, contradicting the firing condition. So every
feasible shift shares a sign, minimal `|k|` is the placement nearest the unshifted seat,
and for a downward reseat that is the HIGHEST placement available -- already the
least-crossing one.
"""
from __future__ import annotations

from planner.entry_planner_octaves import MAX_SEAM_SHIFT_OCTAVES, seam_octave_shift

# Real keyboard compasses the planner actually seats against, plus the narrow figure
# compass from #0187 (53-89), which is the tightest case in the tree.
_COMPASSES: tuple[tuple[int, int], ...] = ((29, 89), (36, 96), (53, 89))
_LEAPS: tuple[int, ...] = (12, 18, 24, 30)
_WIDTHS: tuple[int, ...] = (0, 7, 14, 21)      # span of the line above its opening note


def _feasible(*, pitches: list[int], prev: int, leap: int,
              compass: tuple[int, int]) -> list[int]:
    """Every whole-octave shift that both fits the compass and closes the seam."""
    lo, hi = compass
    return [k for k in range(-MAX_SEAM_SHIFT_OCTAVES, MAX_SEAM_SHIFT_OCTAVES + 1)
            if k != 0
            and all(lo <= p + 12 * k <= hi for p in pitches)
            and abs(pitches[0] + 12 * k - prev) <= leap]


def _firing_cases():
    for leap in _LEAPS:
        for compass in _COMPASSES:
            lo, hi = compass
            for prev in range(lo, hi + 1, 3):
                for first in range(lo, hi + 1, 3):
                    for width in _WIDTHS:
                        if abs(first - prev) <= leap:
                            continue            # no reseat: the seam is already legal
                        yield [first, first + width], prev, leap, compass


def check_the_feasible_shift_set_is_never_two_signed() -> None:
    """The invariant, exhaustively over the real compasses. 6,128 firing cases at the
    time of writing, none two-signed."""
    fired = 0
    for pitches, prev, leap, compass in _firing_cases():
        feasible = _feasible(pitches=pitches, prev=prev, leap=leap, compass=compass)
        if not feasible:
            continue
        fired += 1
        signs = {k > 0 for k in feasible}
        assert len(signs) == 1, (
            f"two-signed feasible set {sorted(feasible)} for prev={prev} "
            f"first={pitches[0]} leap={leap} compass={compass}: #0173's wontfix rests on "
            f"this being impossible, so reopen it")
    assert fired > 1000, f"only {fired} firing cases: the sweep stopped exercising the reseat"


def check_the_chosen_shift_is_the_one_nearest_the_unshifted_seat() -> None:
    """The consequence that makes a crossing-aware cap vacuous: what the function returns
    is always the feasible shift of least magnitude, i.e. the placement closest to where
    the line wanted to sit -- and, for a downward reseat, the highest one available."""
    for pitches, prev, leap, compass in _firing_cases():
        feasible = _feasible(pitches=pitches, prev=prev, leap=leap, compass=compass)
        chosen = seam_octave_shift(pitches=pitches, prev_pitch=prev, max_leap=leap,
                                   compass=compass)
        if not feasible:
            assert chosen == 0, (
                f"no feasible shift but returned {chosen}: an infeasible seam must be "
                f"left for the checker to report, never forced")
            continue
        assert abs(chosen) == min(abs(k) for k in feasible), (
            f"chose {chosen} from {sorted(feasible)}: not the minimal-magnitude shift")
        if chosen < 0:
            assert chosen == max(feasible), (
                f"downward reseat chose {chosen}, not the highest feasible "
                f"{max(feasible)} -- the least-crossing claim would no longer hold")


def check_a_seam_already_within_the_ceiling_is_left_alone() -> None:
    """The other direction, so a function that always shifted would fail."""
    assert seam_octave_shift(pitches=[60, 64], prev_pitch=62, max_leap=24,
                             compass=(29, 89)) == 0
