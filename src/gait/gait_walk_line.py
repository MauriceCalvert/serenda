"""The gait bass's parallel-perfect guard (``_walk_parallel``), delegating to the
checker's one authority (``checker.piece_checker.is_parallel_perfect_pair``,
#0087).

The walking-line generator this module once held (the bar anchor chooser, the
per-onset candidate filter, the whole-bar line and its two figure lookups) had no
caller and was deleted at the parts core's K11 with its orphaned constants
(nvoice_parts.md S10.6 item 137, A34); only the guard the gait bass reads is left.
"""

from checker.piece_checker import is_parallel_perfect_pair


def _walk_parallel(
    prev_bass: int, prev_fig: int, this_bass: int, this_fig: int,
) -> bool:
    """True if the bass moving prev_bass->this_bass under the melody moving
    prev_fig->this_fig is a parallel perfect (both same direction into the same
    perfect interval mod 12). The gait bass uses this to refuse a candidate
    (``gait_bass._gait_bass_candidates``).

    Delegates to the checker's authority (#0087, A007/L017): the two verticals
    are (melody-over-bass) before and after the move, so the upper argument is
    the melody (the formation's first part) and the lower the bass (its
    foundation). The predicate is SYMMETRIC -- ``is_parallel_perfect_pair``
    compares ``abs(a - b) % 12`` and a same-direction test -- so the order is
    naming only (nvoice_parts.md S10.6 item 137, A34). There is exactly one MIDI
    parallel-perfect predicate in the codebase and it lives in piece_checker;
    this guard must agree with the checker that judges the result, by
    construction rather than by coincidence."""
    return is_parallel_perfect_pair(
        a1=prev_fig, b1=prev_bass, a2=this_fig, b2=this_bass,
    )
