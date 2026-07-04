"""Pure per-candidate rules for the #0017 follower knot re-derivation.

Split out of `episode.render_knots` for M008: the dominant-offset detector, the
interval-class helper, the strong-beat/seam safety gate, the anti-planing
direction test, and the tiered candidate builder. Every function is a pure
function of its keyword inputs (the former nested closures of
`_decouple_locked_knots`, lifted verbatim). `render_knots_decouple` composes
them; nothing here imports back.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Callable

from checker.piece_checker import is_parallel_perfect_pair
from episode.episode_solver import EpisodeKnot
from episode.voice_leading import (
    DissonanceClass,
    dissonance_class,
)
from episode.render_types import StartSeam
from theory.harmony import diatonic_pos_to_midi

_TIER_DELTA_LOW = 2
_TIER_DELTA_HIGH = 16

# A pre-bound safety gate over one candidate pitch level (the per-knot values
# are already closed over by the caller); True = the candidate is admissible.
SafePredicate = Callable[[int], bool]


def _dominant_offset(
    knots: list[EpisodeKnot],
    onset_to_idx: dict[Fraction, int],
    leader_pls: tuple[int, ...],
) -> tuple[int, int]:
    """The most common follower-minus-leader pitch offset and its count."""
    offsets: list[int] = [
        k.pitch_level - leader_pls[onset_to_idx[k.onset]]
        for k in knots
        if k.onset in onset_to_idx
    ]
    assert offsets, "follower knots share no onsets with the grid"
    best: int = min(set(offsets), key=lambda o: (-offsets.count(o), o))
    return best, offsets.count(best)


def _interval_class(pl: int, lower_opening: int, lead_deg: int) -> int:
    """The follower-over-leader interval class (0..6) for pitch level *pl*."""
    return ((((lower_opening - 1 + pl) % 7) + 1) - lead_deg) % 7


def _knot_safe(
    pl: int,
    lower_opening: int,
    lead_deg: int,
    mode: str,
    knot_is_strong: bool,
    is_first_knot: bool,
    start_seam: StartSeam | None,
    root_pc: int,
    scale: tuple[int, ...],
) -> bool:
    """True when a candidate pitch level is a safe re-derivation choice.

    Rejects a unison/octave with the leader (interval class 0 re-creates
    the #0017 doubling), a strong-beat second/seventh (#0054, an unprepared
    strong-beat dissonance no soft cost can move), the mode's tritone pair
    (v1_5 N5), and -- on the FIRST knot -- a candidate that would complete a
    D013 parallel across the start seam (#0008; naturals compared, the piece
    checker remains the authority)."""
    cand_deg: int = ((lower_opening - 1 + pl) % 7) + 1
    ic: int = _interval_class(pl=pl, lower_opening=lower_opening,
                              lead_deg=lead_deg)
    if ic == 0:
        return False
    cls: DissonanceClass = dissonance_class(
        upper_degree=cand_deg, lower_degree=lead_deg, mode=mode,
    )
    if knot_is_strong and cls == DissonanceClass.SECOND_SEVENTH:
        return False
    if cls == DissonanceClass.TRITONE:
        return False
    if start_seam is not None and is_first_knot:
        cand_midi: int = diatonic_pos_to_midi(
            pos=start_seam.follower_base_pos + pl,
            root_pc=root_pc, scale=scale,
        )
        if is_parallel_perfect_pair(
            a1=start_seam.prev_leader_midi,
            b1=start_seam.prev_follower_midi,
            a2=start_seam.leader_first_midi,
            b2=cand_midi,
        ):
            return False
    return True


def _planes_dir(pl: int, prev_pl: int | None, lead_dir: int) -> bool:
    """True when moving to *pl* planes with the leader's last move (#0095)."""
    if prev_pl is None or lead_dir == 0:
        return False
    foll_dir: int = (pl > prev_pl) - (pl < prev_pl)
    return foll_dir != 0 and foll_dir == lead_dir


def _knot_candidates(
    lead_pl: int,
    sign: int,
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    tiers: tuple[frozenset[int], ...],
    prev_pl: int | None,
    lead_dir: int,
    safe: SafePredicate,
) -> list[int]:
    """Candidate pitch levels, relaxing root/third -> chord -> any degree.

    A two-octave window on the follower's side of the leader (starting a
    third away) visits every degree twice, so the anti-repetition rule
    always has an octave-displaced alternative. The first non-empty tier
    wins UNLESS every candidate in it would plane against the leader
    (#0095), in which case the search widens into the next tier for a
    direction-independent chord tone."""
    candidates: list[int] = []
    for tier in tiers:
        tier_cands: list[int] = [
            lead_pl + sign * delta
            for delta in range(_TIER_DELTA_LOW, _TIER_DELTA_HIGH)
            if ((lower_opening - 1 + lead_pl + sign * delta) % 7) + 1
            in tier
            and pl_low <= lead_pl + sign * delta <= pl_high
            and safe(lead_pl + sign * delta)
        ]
        candidates = candidates + [
            c for c in tier_cands if c not in candidates
        ]
        if candidates and any(
            not _planes_dir(pl=c, prev_pl=prev_pl, lead_dir=lead_dir)
            for c in candidates
        ):
            break
    return candidates
