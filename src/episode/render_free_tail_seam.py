"""End-side seam contract (#0008) for the directed free tail.

The tail's final vertical must not complete a D013 parallel into the next
stamp's opening (`next_seam`: the driver renders stamps ahead). Over a pedal
the lower pitch is fixed and only the upper target moves; otherwise the upper
relaxes across the chord first, and the lower leaves the root only when the
upper cannot break the pair. Naturals are compared; the checker stays the
authority. The helpers here are pure -- they return the (possibly unchanged)
target pitch levels so the facade keeps the exact control flow.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.domain import EpisodeSpec, HarmonicGrid, HarmonicSlot, Scoring
from episode.render_knots import _slot_root_third_degrees
from episode.render_seams import _pedal_anchor, _seam_safe_final_pl
from theory.harmony import diatonic_pos_to_midi
from tracer import NULL_TRACER, Tracer


@dataclass(frozen=True)
class _SeamFinals:
    """The seam veto's fixed inputs: each voice's base position, the chord
    tiers the veto relaxes across, and the two voices' final natural MIDI."""
    ft_upper_base: int
    ft_lower_base: int
    ft_tiers: tuple[frozenset[int], ...]
    ft_upper_final: int
    ft_lower_final: int


def _free_tail_seam_finals(
    spec: EpisodeSpec,
    key: str,
    root_pc: int,
    scale: tuple[int, ...],
    ft_lead_v: int,
    pair_other: int,
    upper_open: int,
    lower_open: int,
    upper_open_oct: int,
    lower_open_oct: int,
    target_upper_pl: int,
    target_lower_pl: int,
    end_slot: HarmonicSlot,
    end_chord_degrees: frozenset[int],
    tail_onset: Fraction,
    tail_is_pedal: bool,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> _SeamFinals:
    """Derive the seam veto's base positions, degree tiers, and final natural
    MIDI for both voices. Over a pedal the lower final is the fixed pedal
    pitch; otherwise it is the target's realised pitch. The upper final is
    always the target's realised pitch."""
    ft_upper_base: int = upper_open_oct * 7 + (upper_open - 1)
    ft_lower_base: int = lower_open_oct * 7 + (lower_open - 1)
    ft_tiers: tuple[frozenset[int], ...] = (
        _slot_root_third_degrees(slot=end_slot, frame_key=key),
        end_chord_degrees,
        frozenset(range(1, 8)),
    )
    if tail_is_pedal:
        ftp_deg, ftp_oct = _pedal_anchor(
            spec=spec, key=key, span_start=tail_onset,
            follower_voice=pair_other,
            harmonic_grid=harmonic_grid, scoring=scoring,
        )
        ft_lower_final: int = diatonic_pos_to_midi(
            pos=ftp_oct * 7 + (ftp_deg - 1),
            root_pc=root_pc, scale=scale,
        )
    else:
        ft_lower_final = diatonic_pos_to_midi(
            pos=ft_lower_base + target_lower_pl,
            root_pc=root_pc, scale=scale,
        )
    ft_upper_final: int = diatonic_pos_to_midi(
        pos=ft_upper_base + target_upper_pl,
        root_pc=root_pc, scale=scale,
    )
    return _SeamFinals(
        ft_upper_base=ft_upper_base, ft_lower_base=ft_lower_base,
        ft_tiers=ft_tiers, ft_upper_final=ft_upper_final,
        ft_lower_final=ft_lower_final,
    )


def _free_tail_seam_resolve(
    finals: _SeamFinals,
    ft_next_up: int,
    ft_next_lo: int,
    target_upper_pl: int,
    target_lower_pl: int,
    upper_open: int,
    lower_open: int,
    pl_lo_u: int,
    pl_hi_u: int,
    pl_lo_l: int,
    pl_hi_l: int,
    tail_is_pedal: bool,
    tail_bar: int,
    root_pc: int,
    scale: tuple[int, ...],
    tracer: Tracer = NULL_TRACER,
) -> tuple[int, int]:
    """Resolve the seam veto once a parallel is detected: relax the upper
    target across the chord first, then (only off a pedal, and only when the
    upper cannot break the pair) the lower. Trace each outcome. Returns the
    (possibly moved) (upper, lower) target pitch levels."""
    safe_upper: int | None = _seam_safe_final_pl(
        base_pl=target_upper_pl, opening_degree=upper_open,
        base_pos=finals.ft_upper_base,
        other_final_midi=finals.ft_lower_final,
        next_self_midi=ft_next_up, next_other_midi=ft_next_lo,
        chord_tiers=finals.ft_tiers, pl_bounds=(pl_lo_u, pl_hi_u),
        root_pc=root_pc, scale=scale,
    )
    if safe_upper is not None:
        tracer.trace_decision(
            f"L2e Episode bar {tail_bar}: free-tail upper "
            f"target pl {target_upper_pl} -> {safe_upper} "
            f"vetoes the seam parallel into the next stamp "
            f"(#0008)"
        )
        return safe_upper, target_lower_pl
    if not tail_is_pedal:
        safe_lower: int | None = _seam_safe_final_pl(
            base_pl=target_lower_pl, opening_degree=lower_open,
            base_pos=finals.ft_lower_base,
            other_final_midi=finals.ft_upper_final,
            next_self_midi=ft_next_lo, next_other_midi=ft_next_up,
            chord_tiers=finals.ft_tiers, pl_bounds=(pl_lo_l, pl_hi_l),
            root_pc=root_pc, scale=scale,
        )
        if safe_lower is not None:
            tracer.trace_decision(
                f"L2e Episode bar {tail_bar}: free-tail lower "
                f"target pl {target_lower_pl} -> {safe_lower} "
                f"vetoes the seam parallel into the next "
                f"stamp (#0008)"
            )
            return target_upper_pl, safe_lower
        tracer.trace_decision(
            f"L2e Episode bar {tail_bar}: end-seam veto "
            f"unresolved at the free tail; left to the "
            f"checker (#0008)"
        )
        return target_upper_pl, target_lower_pl
    tracer.trace_decision(
        f"L2e Episode bar {tail_bar}: end-seam veto "
        f"unresolved over the free-tail pedal; left to "
        f"the checker (#0008)"
    )
    return target_upper_pl, target_lower_pl


def _free_tail_seam_targets(
    spec: EpisodeSpec,
    key: str,
    root_pc: int,
    scale: tuple[int, ...],
    ft_lead_v: int,
    pair_other: int,
    upper_open: int,
    lower_open: int,
    upper_open_oct: int,
    lower_open_oct: int,
    target_upper_pl: int,
    target_lower_pl: int,
    end_slot: HarmonicSlot,
    end_chord_degrees: frozenset[int],
    tail_onset: Fraction,
    bar_length: Fraction,
    tail_is_pedal: bool,
    next_seam: dict[int, int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    pl_lo_u: int,
    pl_hi_u: int,
    pl_lo_l: int,
    pl_hi_l: int,
    tracer: Tracer = NULL_TRACER,
) -> tuple[int, int]:
    """Apply the end-side seam contract (#0008) to the free tail's targets:
    build the finals, and when they complete a D013 parallel into the next
    stamp's opening, relax the targets across the chord. The caller guarantees
    both voices are keyed in `next_seam` and passes the end slot's chord
    degrees (computed once at the snap). Returns the resolved targets."""
    ft_next_up: int = next_seam[ft_lead_v]
    ft_next_lo: int = next_seam[pair_other]
    finals: _SeamFinals = _free_tail_seam_finals(
        spec=spec, key=key, root_pc=root_pc, scale=scale,
        ft_lead_v=ft_lead_v, pair_other=pair_other,
        upper_open=upper_open, lower_open=lower_open,
        upper_open_oct=upper_open_oct, lower_open_oct=lower_open_oct,
        target_upper_pl=target_upper_pl, target_lower_pl=target_lower_pl,
        end_slot=end_slot, end_chord_degrees=end_chord_degrees,
        tail_onset=tail_onset, tail_is_pedal=tail_is_pedal,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    if not is_parallel_perfect_pair(
        a1=finals.ft_upper_final, b1=finals.ft_lower_final,
        a2=ft_next_up, b2=ft_next_lo,
    ):
        return target_upper_pl, target_lower_pl
    tail_bar: int = int(tail_onset / bar_length) + 1
    return _free_tail_seam_resolve(
        finals=finals, ft_next_up=ft_next_up, ft_next_lo=ft_next_lo,
        target_upper_pl=target_upper_pl, target_lower_pl=target_lower_pl,
        upper_open=upper_open, lower_open=lower_open,
        pl_lo_u=pl_lo_u, pl_hi_u=pl_hi_u, pl_lo_l=pl_lo_l, pl_hi_l=pl_hi_l,
        tail_is_pedal=tail_is_pedal, tail_bar=tail_bar,
        root_pc=root_pc, scale=scale, tracer=tracer,
    )
