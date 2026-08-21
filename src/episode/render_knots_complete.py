"""Breach-only follower chord completion (#0017 companion).

Where a half-bar harmonic slot's root+third is stated by NEITHER the pinned leader
NOR the follower, one follower knot is retargeted onto the missing member so the two
voices JOINTLY sound the chord (`checker.piece_checker_harmony.check_chord_stated`).

This is the general form of the `render_knots_decouple` re-derivation, which only ran
under the >50% contour LOCK: a follower off the leader's contour but still on a
non-chord tone left the slot's third (or root) unsounded, and nothing steered it there.
Completion runs regardless of the lock and touches ONLY under-stated slots -- a slot
already stated is left byte-identical, so an episode that passes today is unchanged and
the blast radius is exactly the slots that currently fault. The retarget is a solver
TARGET, not a forced note: the joint solve still prices parallels / spacing / dissonance,
so completion never overrides a hard safety filter (it prefers the complement, D010).
Split from `render_knots_decouple` to keep that module under the M008 cap.
"""
from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain import HarmonicSlot
from episode.episode_solver import EpisodeKnot, classify_beat
from episode.render_knots_context import _slot_root_third_degrees
from episode.render_knots_decouple_rules import _knot_candidates, _knot_safe
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import slot_at

if TYPE_CHECKING:
    from episode.render_knots_decouple import _DecoupleContext


def _pick_retarget_knot(
    *,
    fk: list[tuple[int, EpisodeKnot]],
    wanted: frozenset[int],
    used: set[int],
    metre: tuple[int, int],
) -> tuple[int, EpisodeKnot] | None:
    """A follower knot in the slot that may carry a missing chord tone: not already
    retargeted (`used`) and not already ON a needed degree (so completion never drops a
    tone the slot still needs). A strong beat is preferred; a weak beat is the fallback."""
    weak: tuple[int, EpisodeKnot] | None = None
    for j, k in fk:
        if j in used or k.degree in wanted:
            continue
        if classify_beat(onset=k.onset, metre=metre) == "strong":
            return j, k
        if weak is None:
            weak = (j, k)
    return weak


def _retarget_knot(
    *, k: EpisodeKnot, md: int, idx: int, ctx: _DecoupleContext,
) -> EpisodeKnot | None:
    """Retarget one follower knot onto the missing chord degree *md*, on the follower's
    own side of the leader and within its tessitura, nearest the leader. None when no
    safe pitch level carries that degree (the slot then stays as it was)."""
    lead_pl: int = ctx.leader_pls[idx]
    lead_deg: int = ctx.leader_degrees[idx]
    knot_is_strong: bool = classify_beat(onset=k.onset, metre=ctx.metre) == "strong"

    def safe(pl: int) -> bool:
        return _knot_safe(
            pl=pl, lower_opening=ctx.lower_opening, lead_deg=lead_deg,
            mode=ctx.mode, knot_is_strong=knot_is_strong,
            is_first_knot=k.onset == ctx.first_grid_onset,
            start_seam=ctx.start_seam, root_pc=ctx.root_pc, scale=ctx.scale,
        )

    candidates: list[int] = _knot_candidates(
        lead_pl=lead_pl, sign=ctx.sign, lower_opening=ctx.lower_opening,
        pl_low=ctx.pl_low, pl_high=ctx.pl_high,
        tiers=(frozenset({md}),), prev_pl=None, lead_dir=0, safe=safe,
    )
    if not candidates:
        return None
    new_pl: int = min(candidates, key=lambda pl: abs(pl - lead_pl))
    return EpisodeKnot(
        onset=k.onset,
        degree=((ctx.lower_opening - 1 + new_pl) % 7) + 1,  # lawcheck: L028 diatonic-degree wrap, an identity (as in _rederive_one_knot)
        pitch_level=new_pl,
    )


def complete_understated_slots(
    *, knots: list[EpisodeKnot], f_grid: TransformedGrid, ctx: _DecoupleContext,
) -> list[EpisodeKnot]:
    """Retarget one follower knot per under-stated slot onto a missing root/third."""
    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(f_grid.positions)
    }
    start_at: dict[Fraction, Fraction] = {
        onset: slot_at(grid=ctx.harmonic_grid, onset=onset).start
        for onset, _d in f_grid.positions
    }
    slot_by_start: dict[Fraction, HarmonicSlot] = {
        slot_at(grid=ctx.harmonic_grid, onset=onset).start:
            slot_at(grid=ctx.harmonic_grid, onset=onset)
        for onset, _d in f_grid.positions
    }

    out: list[EpisodeKnot] = list(knots)
    used: set[int] = set()
    for start in sorted(slot_by_start):
        slot: HarmonicSlot = slot_by_start[start]
        wanted: frozenset[int] = _slot_root_third_degrees(slot=slot, frame_key=ctx.frame_key)
        leader_covers: frozenset[int] = wanted & frozenset(
            ctx.leader_degrees[i]
            for onset, i in onset_to_idx.items()
            if start_at[onset] == start and i < len(ctx.leader_degrees)
        )
        fk: list[tuple[int, EpisodeKnot]] = [
            (j, k) for j, k in enumerate(out)
            if start_at.get(k.onset, slot_at(grid=ctx.harmonic_grid, onset=k.onset).start) == start
        ]
        follower_covers: frozenset[int] = wanted & frozenset(k.degree for _, k in fk)
        for md in sorted(wanted - leader_covers - follower_covers):
            cand: tuple[int, EpisodeKnot] | None = _pick_retarget_knot(
                fk=fk, wanted=wanted, used=used, metre=ctx.metre,
            )
            if cand is None:
                continue
            j, k = cand
            idx: int | None = onset_to_idx.get(k.onset)
            if idx is None:
                continue
            new: EpisodeKnot | None = _retarget_knot(k=k, md=md, idx=idx, ctx=ctx)
            if new is not None:
                out[j] = new
                used.add(j)
    return out
