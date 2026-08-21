"""#0017 follower knot re-derivation: keep the follower off the leader's contour.

Split out of `episode.render_knots` for M008. A follower whose knots copy the
leader's contour at one constant offset (octave doubling = offset 0) pins the
solver into planing; this module detects that lock and re-derives every knot
from its slot's chord tones on the follower's own side of the leader, thinning
the knot mask to strong beats if the lock persists. The pure per-candidate rules
live in `render_knots_decouple_rules`; the slot root/third targets in
`render_knots_context`. `render_knots` re-imports `_decouple_locked_knots`.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_solver import EpisodeKnot, classify_beat
from episode.render_knots_complete import complete_understated_slots
from episode.render_knots_context import _slot_root_third_degrees
from episode.render_knots_decouple_rules import (
    _dominant_offset,
    _interval_class,
    _knot_candidates,
    _knot_safe,
    _planes_dir,
)
from episode.render_types import StartSeam
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import (
    chord_degrees_in_frame,
    slot_at,
)
from tracer import NULL_TRACER, Tracer
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    parse_key,
)

_ALL_DEGREES = frozenset(range(1, 8))
_PERFECT_FIFTH_CLASS = 4


@dataclass(frozen=True)
class _KnotStep:
    """One re-derived knot plus the loop-carried state it hands the next knot.

    *prev_pl*/*prev_iv*/*prev_lead_pl* are None only on the pass-through knot
    (no grid index), which leaves the carried state unchanged."""
    knot: EpisodeKnot
    prev_pl: int | None
    prev_iv: int | None
    prev_lead_pl: int | None


def _rank_candidates(
    candidates: list[int],
    lead_pl: int,
    lower_opening: int,
    lead_deg: int,
    prev_pl: int | None,
    prev_iv: int | None,
    lead_dir: int,
) -> int:
    """The winning pitch level: anti-planing first (#0095), then avoid a
    consecutive perfect fifth, then avoid repeating the previous level, then
    nearest the leader."""
    ranked: list[int] = sorted(
        candidates,
        key=lambda pl: (
            _planes_dir(pl=pl, prev_pl=prev_pl, lead_dir=lead_dir),
            _interval_class(pl=pl, lower_opening=lower_opening,
                            lead_deg=lead_deg) == _PERFECT_FIFTH_CLASS
            and prev_iv == _PERFECT_FIFTH_CLASS,
            pl == prev_pl,
            abs(pl - lead_pl),
        ),
    )
    return ranked[0]


def _rederive_one_knot(
    k: EpisodeKnot,
    idx: int,
    ctx: "_DecoupleContext",
    prev_pl: int | None,
    prev_iv: int | None,
    prev_lead_pl: int | None,
) -> _KnotStep:
    """Re-derive one follower knot from its slot chord tones (#0017)."""
    lead_pl: int = ctx.leader_pls[idx]
    lead_deg: int = ctx.leader_degrees[idx]
    slot: HarmonicSlot = slot_at(grid=ctx.harmonic_grid, onset=k.onset)
    targets: frozenset[int] = _slot_root_third_degrees(
        slot=slot, frame_key=ctx.frame_key,
    )
    knot_is_strong: bool = classify_beat(onset=k.onset, metre=ctx.metre) == "strong"
    lead_dir: int = (
        (lead_pl > prev_lead_pl) - (lead_pl < prev_lead_pl)
        if prev_lead_pl is not None else 0
    )
    chord_degs: frozenset[int] = chord_degrees_in_frame(
        slot=slot, frame_key=ctx.frame_key,
    )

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
        tiers=(targets, chord_degs, _ALL_DEGREES),
        prev_pl=prev_pl, lead_dir=lead_dir, safe=safe,
    )
    if not candidates:
        return _KnotStep(
            knot=k, prev_pl=k.pitch_level,
            prev_iv=_interval_class(pl=k.pitch_level,
                                    lower_opening=ctx.lower_opening,
                                    lead_deg=lead_deg),
            prev_lead_pl=lead_pl,
        )
    new_pl: int = _rank_candidates(
        candidates=candidates, lead_pl=lead_pl,
        lower_opening=ctx.lower_opening, lead_deg=lead_deg,
        prev_pl=prev_pl, prev_iv=prev_iv, lead_dir=lead_dir,
    )
    return _KnotStep(
        knot=EpisodeKnot(
            onset=k.onset,
            degree=((ctx.lower_opening - 1 + new_pl) % 7) + 1,
            pitch_level=new_pl,
        ),
        prev_pl=new_pl,
        prev_iv=_interval_class(pl=new_pl, lower_opening=ctx.lower_opening,
                                lead_deg=lead_deg),
        prev_lead_pl=lead_pl,
    )


def _rederive_knots(
    f_knots: list[EpisodeKnot],
    onset_to_idx: dict[Fraction, int],
    ctx: "_DecoupleContext",
) -> list[EpisodeKnot]:
    """Re-derive every follower knot, threading the loop-carried prev state."""
    rederived: list[EpisodeKnot] = []
    prev_pl: int | None = None
    prev_iv: int | None = None
    prev_lead_pl: int | None = None
    for k in f_knots:
        idx: int | None = onset_to_idx.get(k.onset)
        if idx is None:
            rederived.append(k)
            continue
        step: _KnotStep = _rederive_one_knot(
            k=k, idx=idx, ctx=ctx, prev_pl=prev_pl, prev_iv=prev_iv,
            prev_lead_pl=prev_lead_pl,
        )
        rederived.append(step.knot)
        prev_pl = step.prev_pl
        prev_iv = step.prev_iv
        prev_lead_pl = step.prev_lead_pl
    return rederived


def _thin_to_strong(
    rederived: list[EpisodeKnot],
    f_grid: TransformedGrid,
    metre: tuple[int, int],
) -> list[EpisodeKnot]:
    """Keep only the structural endpoints and strong-beat knots."""
    first_onset: Fraction = f_grid.positions[0][0]
    last_onset: Fraction = f_grid.positions[-1][0]
    return [
        k for k in rederived
        if k.onset in (first_onset, last_onset)
        or classify_beat(onset=k.onset, metre=metre) == "strong"
    ]


@dataclass(frozen=True)
class _DecoupleContext:
    """The per-call invariants the re-derivation reads for every knot."""
    leader_pls: tuple[int, ...]
    leader_degrees: tuple[int, ...]
    lower_opening: int
    pl_low: int
    pl_high: int
    sign: int
    harmonic_grid: HarmonicGrid
    frame_key: str
    mode: str
    metre: tuple[int, int]
    root_pc: int
    scale: tuple[int, ...]
    first_grid_onset: Fraction
    start_seam: StartSeam | None


def _decouple_locked_knots(
    f_knots: list[EpisodeKnot],
    f_grid: TransformedGrid,
    leader_pls: tuple[int, ...],
    leader_degrees: tuple[int, ...],
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[EpisodeKnot]:
    """#0017: a follower whose knots copy the leader's contour at one
    constant offset (octave doubling included as offset 0) pins the
    solver into planing -- no cost can escape a pinned position, so a
    densely knotted follower renders as faux-bourdon. When more than
    half the knots sit at a single offset from the resampled leader,
    every knot is re-derived from its slot's chord tones: the nearest
    root or third on the follower's own SIDE of the leader (below for
    the lower voice, above for the upper -- L004), never closer than a
    third, with consecutive knots forbidden to repeat a pitch level.
    The vertical interval then varies with the harmony instead of
    photocopying the contour (D004), and every knot is a chord tone
    of its slot. If a single offset still covers more than half the
    knots afterwards (the leader itself riding the chord), the knot
    mask is thinned to strong beats plus the structural endpoints so
    the solver can move contrarily between them. Deterministic and
    traced.

    Two passes, in order: (1) `_lock_rederive` -- the contour-lock re-derivation
    above, a no-op when the follower is not locked; (2) `complete_understated_slots`
    -- breach-only chord completion that runs REGARDLESS of the lock, retargeting one
    follower knot onto a slot's missing root/third where neither voice states it (the
    lock gate was too narrow: a follower off the leader's contour but still on a
    non-chord tone left the chord unstated). Completion touches only under-stated
    slots, so a stated episode is byte-identical (render_knots_complete)."""
    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(f_grid.positions)
    }
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    ctx: _DecoupleContext = _DecoupleContext(
        leader_pls=leader_pls, leader_degrees=leader_degrees,
        lower_opening=lower_opening, pl_low=pl_low, pl_high=pl_high,
        sign=1 if follower_is_above else -1, harmonic_grid=harmonic_grid,
        frame_key=frame_key, mode=mode, metre=metre, root_pc=root_pc,
        scale=scale, first_grid_onset=f_grid.positions[0][0],
        start_seam=start_seam,
    )
    knots: list[EpisodeKnot] = _lock_rederive(
        f_knots=f_knots, onset_to_idx=onset_to_idx, leader_pls=leader_pls,
        ctx=ctx, f_grid=f_grid, metre=metre, rep_onset=rep_onset,
        bar_length=bar_length, tracer=tracer,
    )
    # Breach-only chord completion, regardless of the lock: a follower NOT locked to
    # the leader's contour but still on a non-chord tone left the slot's third (or root)
    # unsounded and the lock re-derivation above never ran. Touches only under-stated
    # slots, so a stated episode is byte-identical (render_knots_complete).
    return complete_understated_slots(knots=knots, f_grid=f_grid, ctx=ctx)


def _lock_rederive(
    *,
    f_knots: list[EpisodeKnot],
    onset_to_idx: dict[Fraction, int],
    leader_pls: tuple[int, ...],
    ctx: "_DecoupleContext",
    f_grid: TransformedGrid,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    tracer: Tracer,
) -> list[EpisodeKnot]:
    """The #0017 contour-lock re-derivation: when > half the follower knots sit at one
    offset from the resampled leader, re-derive every knot from its slot's chord tones,
    thinning to strong beats if the lock persists. Returns *f_knots* unchanged when the
    follower is not locked. Hoisted from `_decouple_locked_knots` so completion runs
    after it on both the locked and the not-locked path."""
    offset, count = _dominant_offset(
        knots=f_knots, onset_to_idx=onset_to_idx, leader_pls=leader_pls,
    )
    if count * 2 <= len(f_knots):
        return f_knots
    bar: int = int(rep_onset / bar_length) + 1
    rederived: list[EpisodeKnot] = _rederive_knots(
        f_knots=f_knots, onset_to_idx=onset_to_idx, ctx=ctx,
    )
    tracer.trace_decision(
        f"L2e Episode bar {bar}: follower knots contour-locked to "
        f"leader (offset {offset}, {count}/{len(f_knots)}); knots "
        f"re-derived from slot chord tones (#0017)"
    )
    offset2, count2 = _dominant_offset(
        knots=rederived, onset_to_idx=onset_to_idx, leader_pls=leader_pls,
    )
    if count2 * 2 <= len(rederived):
        return rederived
    thinned: list[EpisodeKnot] = _thin_to_strong(
        rederived=rederived, f_grid=f_grid, metre=metre,
    )
    tracer.trace_decision(
        f"L2e Episode bar {bar}: lock persists after re-derivation "
        f"(offset {offset2}, {count2}/{len(rederived)}); knot mask "
        f"thinned to strong beats ({len(thinned)}/{len(rederived)} "
        f"knots) (#0017)"
    )
    return thinned
