"""Falsifiable detector for follower/leader planing (organum), #0095.

The texture-independence guard (figure_select / render_knots) PREVENTS the
follower from sharing BOTH the leader's attack grid AND its contour direction
across a whole bar; this module is its DETECTOR. A validator that never sees the
defect fail proves nothing (CLAUDE.md), so the detector ships with the real
pre-fix bar-12 organum (invention / Full / C / seed 3331 / arch / 30 bars /
130 bpm) as a fixture it MUST flag, plus a post-fix / contrary-motion bar it
must NOT.

Definition (the guard's own contract): a bar PLANES when, across the
attacks the two voices share, BOTH voices attack at every shared onset AND
every motion between consecutive shared attacks is SIMILAR (same direction,
neither contrary nor oblique). That is the fused single thickened line moving
in parallel the finding reports. One contrary or oblique motion, or a shared
onset where only one voice attacks, breaks the fusion.
"""
from __future__ import annotations

from fractions import Fraction


# A note as the detector sees it: (onset, midi, voice). The detector is
# voice-pair agnostic -- it takes the two voices' (onset, midi) sequences.
Vert = tuple[Fraction, int]


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def bar_planes(
    leader: list[Vert],
    follower: list[Vert],
) -> bool:
    """True when *follower* shares the *leader*'s attack grid AND its contour
    direction across this bar -- the organum signature (#0095).

    Both lists are (onset, midi) for the notes of ONE bar in each voice.
    Planing requires (a) every shared onset is attacked by BOTH voices and
    (b) every motion between consecutive shared attacks is SIMILAR. A bar with
    fewer than two shared attacks cannot show a planing RUN and is not flagged.
    """
    lo: dict[Fraction, int] = dict(leader)
    fo: dict[Fraction, int] = dict(follower)
    shared: list[Fraction] = sorted(set(lo) & set(fo))
    if len(shared) < 2:
        return False
    # Every shared onset must be a real attack in both voices (it is, by
    # construction of `shared`); the run must then be ALL similar.
    similar_run: bool = True
    for o_prev, o_curr in zip(shared, shared[1:]):
        l_dir: int = _sign(lo[o_curr] - lo[o_prev])
        f_dir: int = _sign(fo[o_curr] - fo[o_prev])
        # Oblique (one voice holds) or contrary (opposite signs) breaks it.
        if l_dir == 0 or f_dir == 0 or l_dir != f_dir:
            similar_run = False
            break
    return similar_run


# ---------------------------------------------------------------------------
# Fixtures: the REAL bar-12 verticals from run-0011 (invention/Full/C/3331),
# leader = v1, follower = v0. Pre-fix the whole bar planes (every shared
# attack, all same direction = the bare-fourths organum the operator heard).
# ---------------------------------------------------------------------------

# Pre-fix (the defect): v0 = [64, 60, 71, 67, 69], v1 = [52, 67, 64, 66, 64].
# Shared onsets 11.125, 11.5, 11.5625, 11.625 all move the same direction.
_PREFIX_LEADER: list[Vert] = [
    (Fraction(11, 1) + Fraction(1, 8), 52),
    (Fraction(11, 1) + Fraction(1, 2), 67),
    (Fraction(11, 1) + Fraction(9, 16), 64),
    (Fraction(11, 1) + Fraction(5, 8), 66),
    (Fraction(11, 1) + Fraction(7, 8), 64),
]
_PREFIX_FOLLOWER: list[Vert] = [
    (Fraction(11, 1), 64),
    (Fraction(11, 1) + Fraction(1, 8), 60),
    (Fraction(11, 1) + Fraction(1, 2), 71),
    (Fraction(11, 1) + Fraction(9, 16), 67),
    (Fraction(11, 1) + Fraction(5, 8), 69),
]

# A bar with restored contrary motion (the post-fix bar-13 shape:
# v0 ascending [79, 81, 83] over v1 descending [71, 69, 67]).
_CONTRARY_LEADER: list[Vert] = [
    (Fraction(12, 1) + Fraction(1, 4), 71),
    (Fraction(12, 1) + Fraction(3, 8), 69),
    (Fraction(12, 1) + Fraction(1, 2), 67),
]
_CONTRARY_FOLLOWER: list[Vert] = [
    (Fraction(12, 1) + Fraction(1, 4), 79),
    (Fraction(12, 1) + Fraction(3, 8), 81),
    (Fraction(12, 1) + Fraction(1, 2), 83),
]

# A bar with an oblique motion (one voice holds): not organum.
_OBLIQUE_LEADER: list[Vert] = [
    (Fraction(0), 60),
    (Fraction(1, 4), 62),
    (Fraction(1, 2), 64),
]
_OBLIQUE_FOLLOWER: list[Vert] = [
    (Fraction(0), 55),
    (Fraction(1, 4), 55),  # holds -> oblique
    (Fraction(1, 2), 57),
]


class CheckPlaningDetector:
    def check_prefix_bar12_is_flagged_as_planing(self) -> None:
        # The falsifiable fixture: the real pre-fix organum MUST be detected.
        # If this ever stops failing for the OLD output, the detector is inert.
        assert bar_planes(
            leader=_PREFIX_LEADER, follower=_PREFIX_FOLLOWER,
        ), "the pre-fix bar-12 organum was not detected -- the guard is inert"

    def check_contrary_bar_is_not_flagged(self) -> None:
        assert not bar_planes(
            leader=_CONTRARY_LEADER, follower=_CONTRARY_FOLLOWER,
        ), "a contrary-motion bar must not be flagged as planing"

    def check_oblique_motion_is_not_flagged(self) -> None:
        assert not bar_planes(
            leader=_OBLIQUE_LEADER, follower=_OBLIQUE_FOLLOWER,
        ), "an oblique (one voice holding) bar must not be flagged as planing"

    def check_too_few_shared_attacks_is_not_flagged(self) -> None:
        # A single shared attack cannot form a planing RUN.
        assert not bar_planes(
            leader=[(Fraction(0), 60), (Fraction(1, 4), 62)],
            follower=[(Fraction(0), 55), (Fraction(1, 8), 50)],
        ), "one shared attack is not a run"
