"""Joint solves: the two-voice pair (`solve_episode_pair`) and the K co-equal
voice generalisation (`solve_episode_joint`).

Both co-optimise their voices on the merged attack grid, so the hard parallel /
strong-beat-dissonance vetoes fire on the TRUE realised vertical (D013, A005).
The pairwise orientation frame (lower->upper, register-aware #0059) genuinely
differs from the single-voice leader path in `solver_path`, so those forks are
NOT unified; the SAFE half — each voice's voice-internal melodic cost — is
unified through `_voice_melodic_cost`, which calls the shared `solver_costs`
functions (the same source of truth the single-voice reference uses).

`PAIR_SPIKE_SINK` is the one piece of runtime-mutable module state: the
tractability-spike tools arm it (via the `episode_solver` facade, which
forwards the name here) so `solve_episode_pair` records per-call problem
dimensions. It is `None` in production, where the solve is byte-identical.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import TYPE_CHECKING

from checker.piece_checker import is_parallel_perfect_pair
from subject_generator.harmony import diatonic_pos_to_midi
from subject_generator.sg_constants import CONSONANT_INTERVAL_CLASSES

from episode.solver_constraints import (
    _dissonance_treated,
    _pair_dissonance_cost,
    _vertical_dissonant,
)
from episode.solver_costs import (
    chord_tone_cost,
    contour_cost,
    leap_recovery_cost,
    melodic_tritone_penalty,
    motion_cost,
    phrase_position_cost,
    pitch_return_cost,
    spacing_cost,
    step_cost,
    voice_crossing_cost,
    zigzag_cost,
)
from episode.solver_types import (
    INF,
    PERFECT_INTERVAL_CLASSES,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    EpisodeKnot,
    GridPosition,
    SolverConfig,
    SolverResult,
    _build_grid,
    _compute_contour_targets,
    _pl_to_degree,
    cap_filter_pls,
    classify_beat,
    load_solver_config,
)


if TYPE_CHECKING:
    from common.domain import HarmonicGrid


def _dbg(msg: str) -> None:
    print(f"[pair-diag] {msg}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Joint pair solve (#0057 / #0054 / #0044 / #0050 / #0051 / #0052)
# ---------------------------------------------------------------------------
#
# The per-voice solve optimises one voice against a FIXED partner. On the
# realised episode surface that leaves two leaks the checker then flags (D013,
# R015): the leader is solved blind to the follower (it has no partner to be
# checked against), and the follower sees only an attack-sampled resample of
# the leader, so a leader diminution landing during a follower sustain (or vice
# versa) realises a parallel / strong-beat dissonance that neither solve saw.
# The renderer used to detect these post-hoc and suppress diminutions
# ("repair") -- an illegal downstream fix (D008/D010).
#
# `solve_episode_pair` removes the leak at source: both voices are optimised
# TOGETHER on the merged grid (the sorted union of their attack onsets). On
# that grid every position is a common offset, so the realised vertical is
# always (leader_pl, follower_pl) and the hard constraints -- parallel
# perfects and unprepared strong-beat dissonance -- are checked on the TRUE
# realised surface (D013). A vertical the constraints forbid is infeasible by
# construction (D010 prevention, A005 deterministic). A conflict between two
# pinned knots makes the solve infeasible (returns None): that residue is a
# planner defect (#0054 -- re-pitch the knot), not a solver one.


@dataclass(frozen=True)
class PairVoiceInput:
    """One voice's problem for the joint pair solve.

    Mirrors the per-voice `solve_episode_voice` arguments. `is_above` is the
    register contract (this voice should sound above its partner); it drives
    the voice-crossing cost only.
    """
    rhythm_grid: list[tuple[Fraction, Fraction]]
    knots: list[EpisodeKnot]
    pl_low: int
    pl_high: int
    opening_degree: int
    is_above: bool
    # The voice's diatonic anchor `opening_octave * 7 + (opening_degree - 1)`,
    # the same base the renderer realises MIDI with (`base_pos + pl`). A pitch
    # level is an offset from THIS voice's own base; the two voices anchor at
    # different positions. Register costs (spacing, crossing) are facts about
    # the realised positions and MUST be measured in the shared frame
    # `base_pos + pl`, not the per-voice pl frame (#0059). Pitch-class facts
    # (dissonance, parallels) use `_pl_to_degree` and are anchor-independent,
    # so they are unaffected.
    base_pos: int
    chord_tones_per_beat: list[frozenset[int]] | None = None
    leading_tone_per_beat: list[int | None] | None = None
    figure_targets: list[int | None] | None = None
    # #0095: per-position anti-planing inverted targets. Where set (None
    # elsewhere) the voice pays cfg.anti_planing_pull per step away from
    # the mirror contour the figure selector substituted to keep this
    # voice from copying the other's lone fitting figure into organum. A
    # far stronger pull than figure_targets, because it must overcome the
    # leader contour that otherwise reproduces the parallel motion.
    anti_planing_targets: list[int | None] | None = None
    contour_apex: int = 4
    contour_apex_pos: float = 0.65
    final_pl: int | None = None
    # #0054: soft interior knots. When knot_window > 0, this voice's INTERIOR
    # knots (not the first or last anchor) may deviate up to knot_window
    # diatonic steps from the skeleton pitch, paying knot_pull per step. The
    # skeleton stays authoritative wherever counterpoint permits; a knot
    # yields the minimal step only when a hard rule (parallel / strong-beat
    # dissonance) would otherwise make the pinned vertical infeasible -- the
    # planner-side "pick the nearest legal level" realised through the solve.
    knot_window: int = 0
    knot_pull: float = 0.0
    # When True, the LAST knot is also soft (within knot_window). Used for a
    # directed free tail, whose final knot is a target the tail steers toward
    # rather than a hard structural pin -- so it may yield the minimal step to
    # keep the realised surface clean. The first knot stays the hard anchor
    # (the continuity seed from the previous repetition).
    knot_soft_last: bool = False
    # The capability bound (#0111 Stage 2.1), in THIS voice's base_pos pl-frame:
    # the inclusive compass band [comp_pl_low, comp_pl_high] and, for a natural
    # brass, the gapped allowed-pl set (None for every chromatic body and the
    # keyboard). The solver enumerates legal pls within this bound, so an
    # out-of-compass figure is never produced (D010 prevent). comp_pl_low None =
    # no capability threaded (a direct-solver fixture) -> the bound is inert and
    # the enumeration is byte-identical. Built by render_grids.capability_pl_bounds
    # at the render layer (where base_pos and the key are known).
    comp_pl_low: int | None = None
    comp_pl_high: int | None = None
    allowed_pls: frozenset[int] | None = None


@dataclass(frozen=True)
class PairBoundary:
    """The next repetition's pinned opening vertical, for the cross-rep
    boundary veto (#0023, prevention at source). The joint solve rejects a
    final vertical whose realised motion into this opening forms a parallel
    perfect -- the per-rep solve's one blind spot, since rep N+1's opening is
    fixed and outside rep N's grid. The follower's soft last knot guarantees a
    non-paralleling final vertical exists. MIDI is computed via the same
    (base_pos + pl) realisation the renderer uses, so the check sees the
    pitches that will actually sound."""
    next_leader_midi: int
    next_follower_midi: int
    leader_base_pos: int
    follower_base_pos: int
    root_pc: int
    scale: tuple[int, ...]


# Joint state: (leader_pp, leader_pv, follower_pp, follower_pv) -- each
# voice's two most recent ATTACK pitch levels (pv = currently sounding).
PairState = tuple[int, int, int, int]


# --- Tractability-spike instrumentation (v1.7 Phase 1 gate) ----------------
# When this sink is a list, `solve_episode_pair` appends one dict per call
# recording the real K=2 problem dimensions and the UNPRUNED reachable-state
# count per column (captured before the beam prune). This is the empirical
# baseline the joint-K spike (`joint_tractability.py`) validates its own K=2
# count against, and the real-input source it builds the joint-3 problem from.
# Default None: the production solve pays nothing and is byte-identical.
PAIR_SPIKE_SINK: list[dict] | None = None


def solve_episode_pair(
    leader: PairVoiceInput,
    follower: PairVoiceInput,
    metre: tuple[int, int],
    mode: str,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    config: SolverConfig | None = None,
    boundary: PairBoundary | None = None,
    debug_label: str | None = None,
) -> tuple[SolverResult, SolverResult] | None:
    """Co-optimise both episode voices on the merged grid.

    Returns (leader_result, follower_result) sampled at each voice's OWN
    grid, or None when the hard constraints admit no path -- a pinned-knot
    conflict the planner must resolve (#0054). The melodic costs of each
    voice fire at that voice's attacks; the pairwise costs and the hard
    parallel / strong-beat-dissonance vetoes fire on the realised vertical at
    every merged position.

    The follower is the voice licensed to suspend (a repeated pitch into a
    dissonant strong beat that then resolves down by step); the leader, like
    a cantus, may never repeat. The dissonance at a departed vertical is
    attributed to whichever voice attacks next (the resolver).
    """
    cfg: SolverConfig = config if config is not None else load_solver_config()

    # --- per-voice grids (reuse the single-voice builder) ---
    l_grid_pos: list[GridPosition] = _build_grid(
        rhythm_grid=leader.rhythm_grid, knots=leader.knots, metre=metre,
        chord_tones_per_beat=leader.chord_tones_per_beat,
        leading_tone_per_beat=leader.leading_tone_per_beat,
    )
    f_grid_pos: list[GridPosition] = _build_grid(
        rhythm_grid=follower.rhythm_grid, knots=follower.knots, metre=metre,
        chord_tones_per_beat=follower.chord_tones_per_beat,
        leading_tone_per_beat=follower.leading_tone_per_beat,
    )

    # Widen pl ranges to include all knot pls (the skeleton is authoritative).
    # The band stays WIDE so the per-pl degree precompute (l_deg/f_deg) and the
    # hard-knot singletons it must look up are covered; the capability compass
    # bound is applied to the FREE enumeration in `_voice_legal` (#0111 Stage 2.1,
    # cap_filter_pls), not by narrowing this band (which would drop a hard knot
    # from the degree map).
    l_low: int = min([leader.pl_low] + [k.pitch_level for k in leader.knots])
    l_high: int = max([leader.pl_high] + [k.pitch_level for k in leader.knots])
    f_low: int = min([follower.pl_low] + [k.pitch_level for k in follower.knots])
    f_high: int = max([follower.pl_high] + [k.pitch_level for k in follower.knots])

    l_contour: list[int] = _compute_contour_targets(
        grid=l_grid_pos, pl_low=l_low, pl_high=l_high,
        contour_apex=leader.contour_apex, contour_apex_pos=leader.contour_apex_pos,
    )
    f_contour: list[int] = _compute_contour_targets(
        grid=f_grid_pos, pl_low=f_low, pl_high=f_high,
        contour_apex=follower.contour_apex, contour_apex_pos=follower.contour_apex_pos,
    )

    l_onset_idx: dict[Fraction, int] = {
        gp.onset: i for i, gp in enumerate(l_grid_pos)
    }
    f_onset_idx: dict[Fraction, int] = {
        gp.onset: i for i, gp in enumerate(f_grid_pos)
    }

    merged: list[Fraction] = sorted(set(l_onset_idx) | set(f_onset_idx))
    assert merged[0] == l_grid_pos[0].onset == f_grid_pos[0].onset, (
        "Both voices must open on the merged grid's first onset"
    )
    assert l_grid_pos[0].is_knot and f_grid_pos[0].is_knot, (
        "Both voices' first grid position must be a knot (the seed vertical)"
    )

    n: int = len(merged)
    beat: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    def _voice_legal(
        grid_pos: list[GridPosition], lo: int, hi: int, window: int,
        soft_last: bool, comp_low: int | None, comp_high: int | None,
        allowed: frozenset[int] | None,
    ) -> tuple[list[list[int]], list[int | None]]:
        """Per-grid-index (legal pls, knot anchor). A non-knot ranges freely
        WITHIN the voice's capability (#0111 Stage 2.1 -- an out-of-compass
        figure is never produced, D010 prevent); a knot is the singleton skeleton
        pl -- except a soft knot (window > 0) which may deviate within +/-window
        (capability-filtered) and pays the knot_pull toward its anchor (#0054).
        Interior knots are soft; the last knot is soft only when soft_last; the
        first knot (the seed) is always the hard anchor. A HARD knot is left at
        its skeleton pl even off-compass (the skeleton must render, D015); the
        register authority seats it -- a residual off-compass hard knot surfaces
        as a checker fault, not papered over here."""
        gn: int = len(grid_pos)
        legal: list[list[int]] = []
        anchor: list[int | None] = []
        for i, gp in enumerate(grid_pos):
            if not gp.is_knot:
                legal.append(cap_filter_pls(
                    range(lo, hi + 1), comp_low, comp_high, allowed,
                ))
                anchor.append(None)
                continue
            assert gp.knot_pl is not None
            kpl: int = gp.knot_pl
            is_interior: bool = 0 < i < gn - 1
            is_soft_last: bool = soft_last and i == gn - 1 and i > 0
            if window > 0 and (is_interior or is_soft_last):
                win: list[int] = cap_filter_pls(
                    [pl for pl in range(kpl - window, kpl + window + 1)
                     if lo <= pl <= hi],
                    comp_low, comp_high, allowed,
                )
                legal.append(win if win else [kpl])
                anchor.append(kpl)
            else:
                legal.append([kpl])
                anchor.append(None)
        return legal, anchor

    l_legal, l_anchor = _voice_legal(
        l_grid_pos, l_low, l_high, leader.knot_window, leader.knot_soft_last,
        leader.comp_pl_low, leader.comp_pl_high, leader.allowed_pls,
    )
    f_legal, f_anchor = _voice_legal(
        f_grid_pos, f_low, f_high, follower.knot_window, follower.knot_soft_last,
        follower.comp_pl_low, follower.comp_pl_high, follower.allowed_pls,
    )

    l_od: int = leader.opening_degree
    f_od: int = follower.opening_degree
    # Register frame offset (#0059): a follower pl `f_c` realises at diatonic
    # position `follower.base_pos + f_c`, a leader pl `l_c` at
    # `leader.base_pos + l_c`. Spacing and crossing are facts about those
    # realised positions, so compare the follower in the leader's frame by
    # adding `reg_off = follower.base_pos - leader.base_pos` to every follower
    # pl. When the two voices share an anchor (`reg_off = 0`) the comparison
    # is the raw-pl one, so same-octave pairs are byte-identical.
    reg_off: int = follower.base_pos - leader.base_pos
    # A soft last knot is not a hard termination target -- its knot_pull
    # already steers toward the anchor while leaving it free to yield a step.
    l_final: int | None = (
        None if leader.knot_soft_last and leader.knot_window > 0
        else (leader.final_pl if leader.final_pl is not None
              else l_grid_pos[-1].knot_pl)
    )
    f_final: int | None = (
        None if follower.knot_soft_last and follower.knot_window > 0
        else (follower.final_pl if follower.final_pl is not None
              else f_grid_pos[-1].knot_pl)
    )

    n_minus1: int = max(n - 1, 1)
    inf: float = INF

    # Seed: both voices attack the first onset (both knots).
    l_seed: int = l_grid_pos[0].knot_pl
    f_seed: int = f_grid_pos[0].knot_pl
    assert l_seed is not None and f_seed is not None
    seed: PairState = (l_seed, l_seed, f_seed, f_seed)

    # `_pl_to_degree` is a hot modular one-liner the inner DP walk calls per
    # state and per candidate (millions of times). The opening degree is fixed
    # for the solve and every legal pitch level lies in the voice's
    # [low, high] band (`_voice_legal` ranges over exactly that), so the whole
    # mapping is precomputable once. A flat dict drops the per-call overhead;
    # byte-identical (same value for every pl either voice can take).
    l_deg: dict[int, int] = {
        pl: _pl_to_degree(pl=pl, opening_degree=l_od)
        for pl in range(l_low, l_high + 1)
    }
    f_deg: dict[int, int] = {
        pl: _pl_to_degree(pl=pl, opening_degree=f_od)
        for pl in range(f_low, f_high + 1)
    }

    cost_map: list[dict[PairState, float]] = [{} for _ in range(n)]
    pred_map: list[dict[PairState, PairState | None]] = [{} for _ in range(n)]
    cost_map[0][seed] = 0.0
    pred_map[0][seed] = None

    # Spike: per-column unpruned reachable-state counts (None = inactive).
    spike_cols: list[dict] | None = [] if PAIR_SPIKE_SINK is not None else None

    for p in range(1, n):
        o: Fraction = merged[p]
        bs: str = beat[p]
        prev_bs: str = beat[p - 1]
        phrase_frac: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * (p / n_minus1)
        )
        phrase_frac_prev: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * ((p - 1) / n_minus1)
        )

        l_i: int | None = l_onset_idx.get(o)
        f_i: int | None = f_onset_idx.get(o)
        l_att: bool = l_i is not None
        f_att: bool = f_i is not None

        l_cands_base: list[int] | None = l_legal[l_i] if l_att else None
        f_cands_base: list[int] | None = f_legal[f_i] if f_att else None
        l_anchor_p: int | None = l_anchor[l_i] if l_att else None
        f_anchor_p: int | None = f_anchor[f_i] if f_att else None
        # pp is "real" (history exists) only from a voice's 3rd attack on,
        # matching the single-voice t>=2 rule (its grid index >= 2).
        l_pp_real: bool = l_att and l_i >= 2
        f_pp_real: bool = f_att and f_i >= 2

        curr_cost: dict[PairState, float] = {}
        curr_pred: dict[PairState, PairState | None] = {}

        # Per-column memo of the single-voice melodic cost. `_voice_melodic_cost`
        # is pure and, within a column, depends only on a voice's own
        # (prev_prev, prev, curr) pitch levels -- beat, phrase fraction and the
        # grid slot are column-constant. But the nested state x l_c x f_c walk
        # recomputes the leader cost for every unrelated follower candidate (and
        # vice versa), so the same value is paid for thousands of times. The memo
        # returns the IDENTICAL float, accumulated at the same point, so the
        # solved path is byte-identical -- it just stops re-deriving it. This was
        # ~40% of the episode-solver self-time.
        l_cost_memo: dict[tuple[int, int, int], float] = {}
        f_cost_memo: dict[tuple[int, int, int], float] = {}
        # The pairwise costs are pure too: motion on (l_pv, l_c, f_pv, f_c), and
        # spacing/crossing only on the realised candidate pair (l_c, f_c) since
        # reg_off is solve-constant. Same per-column reuse argument, same
        # byte-identical accumulation (each value added at its original point).
        motion_memo: dict[tuple[int, int, int, int], float] = {}
        geom_memo: dict[tuple[int, int], tuple[float, float]] = {}

        for st, base_cost in cost_map[p - 1].items():
            l_pp, l_pv, f_pp, f_pv = st
            l_cands: list[int] = l_cands_base if l_att else [l_pv]
            f_cands: list[int] = f_cands_base if f_att else [f_pv]

            l_pv_deg: int = l_deg[l_pv]
            f_pv_deg: int = f_deg[f_pv]

            for l_c in l_cands:
                l_c_deg: int = l_deg[l_c]
                l_dir: int = l_c - l_pv
                for f_c in f_cands:
                    f_dir: int = f_c - f_pv

                    # --- HARD: spacing ceiling (HC2) ---
                    # Register distance in the realised frame (#0059).
                    f_c_reg: int = f_c + reg_off
                    if abs(l_c - f_c_reg) > cfg.max_spacing:
                        continue

                    f_c_deg: int = f_deg[f_c]

                    # Oriented vertical (lower voice up): consonance/perfect
                    # class is direction-sensitive, so measure from whichever
                    # voice is the register bass to the voice above it. The
                    # leader's register contract (is_above) fixes the order.
                    if leader.is_above:
                        up_c_deg, lo_c_deg = l_c_deg, f_c_deg
                        up_pv_deg, lo_pv_deg = l_pv_deg, f_pv_deg
                    else:
                        up_c_deg, lo_c_deg = f_c_deg, l_c_deg
                        up_pv_deg, lo_pv_deg = f_pv_deg, l_pv_deg
                    curr_iv: int = (up_c_deg - lo_c_deg) % 7

                    # --- HARD: anti-stasis / suspension license ---
                    # Leader, like a cantus, may never repeat its sounding
                    # pitch on an attack.
                    if l_att and l_c == l_pv:
                        continue
                    f_repeat: bool = f_att and f_c == f_pv
                    susp_chain: float = 0.0
                    if f_repeat:
                        licensed: bool = (
                            bs == "strong"
                            and phrase_frac >= cfg.suspension_zone_onset
                            and (not f_pp_real or f_pp != f_pv)
                            and _vertical_dissonant(up_c_deg, lo_c_deg, mode)
                        )
                        if not licensed:
                            continue
                        if f_pp_real and f_pp == f_pv + 1:
                            susp_chain = cfg.suspension_chain_reward
                    # Suspension resolution: after a licensed follower repeat
                    # (its previous two attacks equal), the only legal next
                    # follower move is a step down (R015).
                    if (
                        f_att and f_pp_real and f_pp == f_pv
                        and f_c != f_pv - 1
                    ):
                        continue

                    both_move: bool = l_dir != 0 and f_dir != 0

                    # --- HARD: parallel perfects (HC3) on realised vertical ---
                    if both_move:
                        prev_iv: int = (up_pv_deg - lo_pv_deg) % 7
                        if (
                            prev_iv in PERFECT_INTERVAL_CLASSES
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                            and prev_iv == curr_iv
                            and (f_dir > 0) == (l_dir > 0)
                        ):
                            continue
                        # HC6: similar-motion leaps into a perfect consonance
                        if (
                            (f_dir > 0) == (l_dir > 0)
                            and abs(f_dir) >= 2 and abs(l_dir) >= 2
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                        ):
                            continue

                    # --- HARD: unprepared strong-beat dissonance (R015) on
                    # the DEPARTED vertical -- CADENCE-SCOPED (D012). The
                    # checker errors on an unprepared strong dissonance only at
                    # an authentic cadence and downgrades it to a warning
                    # elsewhere; D012 forbids applying the Fux-strict rule
                    # uniformly. So this is hard only in the pre-cadential zone
                    # (phrase_frac >= cadence_onset); outside it the dissonance
                    # stays a soft cost. "Unprepared" must be PROVABLE: it
                    # requires knowing the resolver's approach. When the only
                    # attacking voice has no in-solve approach history (the
                    # seed vertical, or a first attack -- its preparation is
                    # cross-boundary, e.g. the previous repetition's note),
                    # the dissonance is not provably unprepared, so it is not
                    # vetoed. Otherwise it is legal only where an attacker with
                    # known approach treats it (suspension or accented passing). ---
                    if (
                        prev_bs == "strong"
                        and phrase_frac_prev >= cfg.cadence_onset
                        and _vertical_dissonant(up_pv_deg, lo_pv_deg, mode)
                    ):
                        treated: bool = (
                            f_att and _dissonance_treated(
                                approach_pl=(f_pp if f_pp_real else None),
                                voice_pl=f_pv, departure_pl=f_c,
                            )
                        ) or (
                            l_att and _dissonance_treated(
                                approach_pl=(l_pp if l_pp_real else None),
                                voice_pl=l_pv, departure_pl=l_c,
                            )
                        )
                        approach_known: bool = (
                            (f_att and f_pp_real) or (l_att and l_pp_real)
                        )
                        if approach_known and not treated:
                            continue

                    # === SOFT COSTS ===
                    c: float = base_cost + susp_chain

                    # Soft-knot pull (#0054): a deviating interior knot pays
                    # toward its skeleton pitch, so the solve keeps the
                    # skeleton exact unless a hard rule forces a step away.
                    if l_anchor_p is not None and l_c != l_anchor_p:
                        c += leader.knot_pull * abs(l_c - l_anchor_p)
                    if f_anchor_p is not None and f_c != f_anchor_p:
                        c += follower.knot_pull * abs(f_c - f_anchor_p)

                    # Leader melodic (only when it attacks). Memoised per
                    # column on the leader's own (pp, pv, cc) -- invariant
                    # across the follower candidates.
                    if l_att:
                        l_key: tuple[int, int, int] = (l_pp, l_pv, l_c)
                        l_mc: float | None = l_cost_memo.get(l_key)
                        if l_mc is None:
                            l_mc = _voice_melodic_cost(
                                pp=(l_pp if l_pp_real else None), pv=l_pv, cc=l_c,
                                deg=l_c_deg, beat=bs, phrase_frac=phrase_frac,
                                final_pl=l_final,
                                chord_tones=l_grid_pos[l_i].chord_tones,
                                lt_deg=l_grid_pos[l_i].leading_tone_degree,
                                figure_t=(leader.figure_targets[l_i]
                                          if leader.figure_targets is not None else None),
                                anti_planing_t=(leader.anti_planing_targets[l_i]
                                                if leader.anti_planing_targets is not None
                                                else None),
                                contour_t=l_contour[l_i], cfg=cfg,
                                pp_deg=(_pl_to_degree(pl=l_pp, opening_degree=l_od)
                                        if l_pp_real else None),
                                pv_deg=l_pv_deg, mode=mode,
                            )
                            l_cost_memo[l_key] = l_mc
                        c += l_mc
                    if f_att:
                        f_key: tuple[int, int, int] = (f_pp, f_pv, f_c)
                        f_mc: float | None = f_cost_memo.get(f_key)
                        if f_mc is None:
                            f_mc = _voice_melodic_cost(
                                pp=(f_pp if f_pp_real else None), pv=f_pv, cc=f_c,
                                deg=f_c_deg, beat=bs, phrase_frac=phrase_frac,
                                final_pl=f_final,
                                chord_tones=f_grid_pos[f_i].chord_tones,
                                lt_deg=f_grid_pos[f_i].leading_tone_degree,
                                figure_t=(follower.figure_targets[f_i]
                                          if follower.figure_targets is not None else None),
                                anti_planing_t=(follower.anti_planing_targets[f_i]
                                                if follower.anti_planing_targets is not None
                                                else None),
                                contour_t=f_contour[f_i], cfg=cfg,
                                pp_deg=(_pl_to_degree(pl=f_pp, opening_degree=f_od)
                                        if f_pp_real else None),
                                pv_deg=f_pv_deg, mode=mode,
                            )
                            f_cost_memo[f_key] = f_mc
                        c += f_mc

                    # Pairwise costs on the realised vertical (oriented).
                    mkey: tuple[int, int, int, int] = (l_pv, l_c, f_pv, f_c)
                    mtc: float | None = motion_memo.get(mkey)
                    if mtc is None:
                        mtc = motion_cost(
                            prev_follower_pl=f_pv, curr_follower_pl=f_c,
                            prev_leader_pl=l_pv, curr_leader_pl=l_c, config=cfg,
                        )
                        motion_memo[mkey] = mtc
                    c += mtc
                    # Direct motion into a perfect consonance (similar motion).
                    if (
                        both_move and (f_dir > 0) == (l_dir > 0)
                        and curr_iv in PERFECT_INTERVAL_CLASSES
                    ):
                        c += cfg.direct_perfect_cost
                    # Spacing + crossing depend only on the realised candidate
                    # pair; memoise the pair and add each at its original point.
                    gkey: tuple[int, int] = (l_c, f_c)
                    geom: tuple[float, float] | None = geom_memo.get(gkey)
                    if geom is None:
                        geom = (
                            spacing_cost(
                                follower_pl=f_c_reg, leader_pl=l_c, config=cfg,
                            ),
                            voice_crossing_cost(
                                follower_pl=f_c_reg, leader_pl=l_c,
                                is_above=leader.is_above, config=cfg,
                            ),
                        )
                        geom_memo[gkey] = geom
                    c += geom[0]
                    # Perfect consonance on a strong beat (soft taste cost).
                    if bs == "strong" and curr_iv in PERFECT_INTERVAL_CLASSES:
                        c += cfg.perfect_on_strong_cost
                    # Voice crossing: is_above means the LEADER sounds above
                    # the follower (the kernel's contract). Measured in the
                    # realised frame so an actual register inversion is seen
                    # even when the voices anchor in different octaves (#0059).
                    c += geom[1]
                    # Dissonance soft cost on the departed vertical (oriented),
                    # attributed to the resolver (the voice attacking now).
                    # Weak/moderate dissonances stay soft; the strong-beat
                    # ERROR case was already hard-vetoed above.
                    if f_att:
                        c += _pair_dissonance_cost(
                            upper_degree=up_pv_deg, lower_degree=lo_pv_deg,
                            beat_strength=prev_bs,
                            approach_pl=(f_pp if f_pp_real else None),
                            voice_pl=f_pv, departure_pl=f_c,
                            mode=mode, config=cfg,
                        )
                    elif l_att:
                        c += _pair_dissonance_cost(
                            upper_degree=up_pv_deg, lower_degree=lo_pv_deg,
                            beat_strength=prev_bs,
                            approach_pl=(l_pp if l_pp_real else None),
                            voice_pl=l_pv, departure_pl=l_c,
                            mode=mode, config=cfg,
                        )

                    new_l_pp: int = l_pv if l_att else l_pp
                    new_l_pv: int = l_c if l_att else l_pv
                    new_f_pp: int = f_pv if f_att else f_pp
                    new_f_pv: int = f_c if f_att else f_pv
                    ns: PairState = (new_l_pp, new_l_pv, new_f_pp, new_f_pv)

                    if ns not in curr_cost or c < curr_cost[ns]:
                        curr_cost[ns] = c
                        curr_pred[ns] = st

        # Spike: capture the UNPRUNED reachable-state count for this column,
        # plus the predecessor count and candidate-vertical sizes that produced
        # it, before the beam prune discards the tail.
        if spike_cols is not None:
            spike_cols.append({
                "merged_pos": p,
                "beat": bs,
                "prev_states": len(cost_map[p - 1]),
                "l_cands": len(l_cands_base) if l_att else 1,
                "f_cands": len(f_cands_base) if f_att else 1,
                "unpruned_states": len(curr_cost),
            })

        # Beam prune
        if len(curr_cost) > cfg.beam_width:
            top = sorted(curr_cost.items(), key=lambda x: x[1])[:cfg.beam_width]
            curr_cost = {s: cc for s, cc in top}
            curr_pred = {s: curr_pred[s] for s, _cc in top}

        if not curr_cost:
            if debug_label is not None:
                _dbg(
                    f"{debug_label}: pair DP died at merged pos {p} "
                    f"onset={o} beat={bs} prev_beat={prev_bs} "
                    f"l_att={l_att} l_cands={l_cands_base} "
                    f"f_att={f_att} f_cands={f_cands_base} "
                    f"prev_states={len(cost_map[p - 1])}"
                )
            return None
        cost_map[p] = curr_cost
        pred_map[p] = curr_pred

    # Termination: prefer states matching both voices' final pls, and (when a
    # boundary is given) not paralleling into the next rep's pinned opening.
    def _boundary_ok(st: PairState) -> bool:
        if boundary is None:
            return True
        last_l: int = diatonic_pos_to_midi(
            pos=boundary.leader_base_pos + st[1],
            root_pc=boundary.root_pc, scale=boundary.scale,
        )
        last_f: int = diatonic_pos_to_midi(
            pos=boundary.follower_base_pos + st[3],
            root_pc=boundary.root_pc, scale=boundary.scale,
        )
        return not is_parallel_perfect_pair(
            a1=last_l, b1=last_f,
            a2=boundary.next_leader_midi, b2=boundary.next_follower_midi,
        )

    def _pick(require_final: bool, require_boundary: bool) -> PairState | None:
        chosen: PairState | None = None
        lo: float = inf
        for st, c in cost_map[n - 1].items():
            if require_final and l_final is not None and st[1] != l_final:
                continue
            if require_final and f_final is not None and st[3] != f_final:
                continue
            if require_boundary and not _boundary_ok(st):
                continue
            if c < lo:
                lo = c
                chosen = st
        return chosen

    # Final-pl match + boundary-clean is the ideal; relax the boundary, then
    # the final-pl match, before giving up (the soft last knot almost always
    # offers a boundary-clean final vertical).
    best: PairState | None = (
        _pick(require_final=True, require_boundary=True)
        or _pick(require_final=False, require_boundary=True)
        or _pick(require_final=True, require_boundary=False)
        or _pick(require_final=False, require_boundary=False)
    )
    if best is None:
        return None
    best_cost: float = cost_map[n - 1][best]

    # Backtrack the merged path, then sample each voice at its own grid.
    path: list[PairState] = [best]
    for p in range(n - 1, 0, -1):
        pr: PairState | None = pred_map[p].get(path[-1])
        assert pr is not None, f"Pair backtrack failed at merged position {p}"
        path.append(pr)
    path.reverse()

    l_pls_by_onset: dict[Fraction, int] = {}
    f_pls_by_onset: dict[Fraction, int] = {}
    for p, st in enumerate(path):
        l_pls_by_onset[merged[p]] = st[1]
        f_pls_by_onset[merged[p]] = st[3]

    l_pls: list[int] = [l_pls_by_onset[gp.onset] for gp in l_grid_pos]
    f_pls: list[int] = [f_pls_by_onset[gp.onset] for gp in f_grid_pos]
    l_degs: list[int] = [_pl_to_degree(pl=pl, opening_degree=l_od) for pl in l_pls]
    f_degs: list[int] = [_pl_to_degree(pl=pl, opening_degree=f_od) for pl in f_pls]

    leader_result: SolverResult = SolverResult(
        degrees=tuple(l_degs), pitch_levels=tuple(l_pls),
        total_cost=best_cost, cost_breakdown=tuple({} for _ in l_pls),
    )
    follower_result: SolverResult = SolverResult(
        degrees=tuple(f_degs), pitch_levels=tuple(f_pls),
        total_cost=best_cost, cost_breakdown=tuple({} for _ in f_pls),
    )

    if PAIR_SPIKE_SINK is not None:
        assert spike_cols is not None
        PAIR_SPIKE_SINK.append({
            "n": n,
            "l_domain": l_high - l_low + 1,
            "f_domain": f_high - f_low + 1,
            "beam_width": cfg.beam_width,
            "columns": spike_cols,
            "leader": leader,
            "follower": follower,
            "metre": metre,
            "mode": mode,
        })

    return (leader_result, follower_result)


def _voice_melodic_cost(
    pp: int | None,
    pv: int,
    cc: int,
    deg: int,
    beat: str,
    phrase_frac: float,
    final_pl: int | None,
    chord_tones: frozenset[int] | None,
    lt_deg: int | None,
    figure_t: int | None,
    contour_t: int,
    cfg: SolverConfig,
    pp_deg: int | None,
    pv_deg: int,
    mode: str,
    anti_planing_t: int | None = None,
) -> float:
    """A single voice's melodic (voice-internal) cost for an attack moving
    pv -> cc. The SAME melodic source of truth `transition_cost` assembles —
    each term is the shared `solver_costs` function (the unification: one
    expression of step / leap-recovery / zigzag / pitch-return / tritone /
    chord-tone / leading-tone / phrase / figure / contour, called from both the
    pair and joint solves, with the run penalty omitted to match `_find_path`'s
    inner loop). pp_deg/pv_deg/mode are threaded only for the exposed-melodic-
    tritone term (#0062/#0063), which must price the follower path too -- the
    leader-only wiring was inert for seed 42 (its tritone is in the follower
    voice)."""
    total: float = step_cost(prev_pl=pv, curr_pl=cc, config=cfg)
    total += leap_recovery_cost(prev_prev_pl=pp, prev_pl=pv, curr_pl=cc, config=cfg)
    total += zigzag_cost(prev_prev_pl=pp, prev_pl=pv, curr_pl=cc, config=cfg)
    total += pitch_return_cost(prev_prev_pl=pp, curr_pl=cc, config=cfg)
    total += melodic_tritone_penalty(
        prev_prev_pl=pp, prev_pl=pv, curr_pl=cc,
        prev_prev_degree=pp_deg, prev_degree=pv_deg, mode=mode, config=cfg,
    )
    total += chord_tone_cost(
        follower_degree=deg, chord_tones=chord_tones,
        beat_strength=beat, config=cfg,
    )
    if lt_deg is not None and deg == lt_deg:
        total += cfg.leading_tone_bonus
    if final_pl is not None:
        total += phrase_position_cost(
            curr_pl=cc, target_pl=final_pl,
            phrase_position=phrase_frac, config=cfg,
        )
    if anti_planing_t is not None:
        # #0095: a substituted inverted target the figure selector set to
        # keep this voice off the other's lone fitting figure. A strong
        # dedicated pull (it must beat the leader's contour and smoothness
        # that manufacture the organum); supersedes the ordinary figure /
        # contour pull at this position.
        total += cfg.anti_planing_pull * abs(cc - anti_planing_t)
    elif figure_t is not None:
        total += cfg.figure_target_cost * abs(cc - figure_t)
    else:
        total += contour_cost(curr_pl=cc, contour_target_pl=contour_t, config=cfg)
    return total


# ---------------------------------------------------------------------------
# Joint N-voice solve (approach A — v1.7 Phase 5c / #0081)
# ---------------------------------------------------------------------------
#
# `solve_episode_pair` co-optimises TWO voices on the merged grid; the third
# (consort middle) voice was layered reactively against the frozen outer pair
# (`episode_renderer._layer_middle_voice`), and that reactive layer is exactly
# what falls silent in #0081. OD-1 ruled approach A — the joint solve over
# co-equal contenders — the destination. `solve_episode_joint` is that solve,
# generalised to K co-equal FREE voices.
#
# It is the EPISODE solver: during an episode no voice states the subject, so
# all present voices are co-equal contenders (K = voice_count). A voice that is
# legitimately PRIOR — a continuo bass, a ground bass, a voice currently
# stating the subject — is NOT a contender; it stays frozen context on the
# existing `solve_episode_voice(frozen_neighbours=...)` path (the continuo-bass
# exception, OD-1). So this function takes only free voices and no frozen
# context: K here is the co-equal count, < voice_count whenever a prior voice
# is present.
#
# The model is `solve_episode_pair`'s, lifted from one pair to every pair:
#   * each free voice's full melodic cost via `_voice_melodic_cost` (the SAME
#     follower-path cost every voice now pays — consolidating the two-cost-path
#     trap, [[episode-solver-two-cost-paths]]: a term in only one path is inert
#     for the others, and in a joint solve every voice is its own line);
#   * every PAIRWISE term (motion, direct-perfect, dissonance, voice-crossing,
#     perfect-on-strong) summed over all C(K,2) pairs, oriented by realised
#     register (#0059); spacing (hard ceiling + soft cost) between ADJACENT
#     voices in realised order only — soprano-to-bass distance is not a spacing
#     fault, only neighbour distance is;
#   * the hard vetoes — anti-stasis/suspension per voice, parallel-perfect
#     (HC3) and similar-leap-into-perfect (HC6) over all pairs, pre-cadential
#     strong-beat dissonance (R015, D012 cadence-scoped) over all pairs.
# Beam-pruned per column exactly as the pair solve, so the joint state space
# stays bounded (A005: deterministic, no RNG; the beam is order-stable).
JointState = tuple[int, ...]  # flat (pp0, pv0, pp1, pv1, ...), one pair per voice


def _joint_legal_anchor(
    grid_pos: list[GridPosition], lo: int, hi: int, window: int, soft_last: bool,
    comp_low: int | None = None, comp_high: int | None = None,
    allowed: frozenset[int] | None = None,
) -> tuple[list[list[int]], list[int | None]]:
    """Per-grid-index (legal pls, soft-knot anchor) for one free voice. Mirrors
    `solve_episode_pair._voice_legal`: a non-knot ranges freely WITHIN the voice's
    capability (#0111 Stage 2.1); a knot is its singleton skeleton pl, except a
    soft interior knot (or the last knot when soft_last) which may deviate within
    +/-window (capability-filtered) and pays the pull toward its anchor (#0054).
    The first knot (the seed) is always the hard anchor. comp_low None => no
    capability threaded => inert (byte-identical)."""
    gn: int = len(grid_pos)
    legal: list[list[int]] = []
    anchor: list[int | None] = []
    for i, gp in enumerate(grid_pos):
        if not gp.is_knot:
            legal.append(cap_filter_pls(range(lo, hi + 1), comp_low, comp_high, allowed))
            anchor.append(None)
            continue
        assert gp.knot_pl is not None
        kpl: int = gp.knot_pl
        is_interior: bool = 0 < i < gn - 1
        is_soft_last: bool = soft_last and i == gn - 1 and i > 0
        if window > 0 and (is_interior or is_soft_last):
            win: list[int] = cap_filter_pls(
                [pl for pl in range(kpl - window, kpl + window + 1) if lo <= pl <= hi],
                comp_low, comp_high, allowed,
            )
            legal.append(win if win else [kpl])
            anchor.append(kpl)
        else:
            legal.append([kpl])
            anchor.append(None)
    return legal, anchor


def solve_episode_joint(
    voices: list[PairVoiceInput],
    metre: tuple[int, int],
    mode: str,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    config: SolverConfig | None = None,
    functions: list[str] | None = None,
    tessitura_targets: list[int | None] | None = None,
    harmonic_grid: "HarmonicGrid | None" = None,
    frame_key: str | None = None,
    debug_label: str | None = None,
) -> tuple[SolverResult, ...] | None:
    """Co-optimise K co-equal free voices on their merged attack grid
    (approach A, OD-1). `voices` is in nominal register order, TOP FIRST
    (index 0 = highest); that order is the voice-crossing contract (voice a
    should sound above voice b for a < b). Returns one SolverResult per voice,
    sampled at that voice's OWN grid, or None when the hard constraints admit
    no path. K=2 is handled by `solve_episode_pair` (untouched, byte-identical
    corpus); the renderer routes here only at K>=3.

    Each voice's melodic cost fires at its own attacks; the pairwise costs and
    the hard parallel / strong-beat-dissonance vetoes fire on the realised
    vertical at every merged position, folded over all voice pairs. The
    register frame is shared (#0059): a voice's pl `c` realises at diatonic
    position `voices[i].base_pos + c`, so spacing and crossing compare realised
    positions, while pitch-class facts (dissonance, parallels) go through
    `_pl_to_degree` and are anchor-independent. A free voice may suspend
    (repeat into a licensed strong-beat dissonance resolving down by step) —
    voice-agnostic (D011), unlike the pair where only the follower may.

    `functions` (F4a) names the contrapuntal function each voice realises
    (function_realisers, FD-9); its per-voice attack domain and melodic cost
    come from that realiser, while this solve keeps the cross-voice vertical
    validity (parallels, dissonance, spacing, crossing -- the ownership split,
    design section 2). `None` (no schedule) realises every co-equal contender as
    `lead`, whose cost IS today's `_voice_melodic_cost`, so the solve is
    byte-identical (the degeneracy guard).

    `tessitura_targets` (F5) is a per-voice register target (joint order);
    `harmonic_grid` / `frame_key` (F4b) let a foundation voice (walking / filler)
    compute its heterogeneous attack grid (FD-10) and read chord context at the
    new onsets. A follower (FD-5) is handed the lead voice's input as its
    referential `lead_material`. The grids the merged timeline walks now come from
    each realiser's `grid_positions` (the realiser's own single build), so a
    computed grid is consumed directly. With `functions is None` every voice is
    `lead`, its grid is the voice's `rhythm_grid`, the targets / harmonic grid /
    lead_material are never consulted, and the solve stays BYTE-IDENTICAL (the
    degeneracy guard).
    """
    cfg: SolverConfig = config if config is not None else load_solver_config()
    k: int = len(voices)
    assert k >= 2, "joint solve needs at least two co-equal voices"
    assert functions is None or len(functions) == k, (
        f"functions must name one realiser per voice (k={k}), got {functions}"
    )
    assert tessitura_targets is None or len(tessitura_targets) == k, (
        f"tessitura_targets must give one target per voice (k={k}), got "
        f"{tessitura_targets}"
    )

    # F4a: each co-equal voice's HORIZONTAL identity -- attack domain and
    # melodic cost -- is produced by a function realiser (function_realisers,
    # FD-9) rather than open-coded here. The merged event-timeline DP, the
    # pairwise vertical terms and the hard vetoes below are unchanged: they are
    # the joint solve's function-agnostic responsibility (the ownership split,
    # design section 2). With no schedule (functions is None) every contender
    # realises as `lead` -- the unrestricted thematic cost that IS today's
    # per-voice `_voice_melodic_cost` -- so the solve stays BYTE-IDENTICAL
    # (joint_degeneracy_test). The imports are local to break the
    # function_realisers <-> solver_pair cycle (the realiser delegates the
    # thematic cost back to `_voice_melodic_cost` in this module).
    from common.constants import FOLLOWER_FUNCTION, LEAD_FUNCTION
    from episode.function_realisers import (
        RealiseRequest,
        VoiceContribution,
        realise,
    )
    # The follower (FD-5) is handed the lead voice's input as its referential
    # `lead_material`. The schedule guarantees exactly one lead per phrase
    # (FunctionSchedule invariant), so the index is unambiguous. functions=None
    # -> no follower -> lead_material never built or consulted (byte-identical).
    lead_idx: int | None = (
        functions.index(LEAD_FUNCTION) if functions is not None else None
    )
    contribs: list[VoiceContribution] = [
        realise(
            function=(functions[i] if functions is not None else LEAD_FUNCTION),
            request=RealiseRequest(
                voice=voices[i], metre=metre, mode=mode, config=cfg,
                tessitura_target=(
                    tessitura_targets[i] if tessitura_targets is not None else None
                ),
                lead_material=(
                    voices[lead_idx]
                    if (functions is not None and functions[i] == FOLLOWER_FUNCTION)
                    else None
                ),
                harmonic_grid=harmonic_grid,
                frame_key=frame_key,
            ),
        )
        for i in range(k)
    ]

    # The merged timeline walks each voice's OWN grid, taken directly from its
    # realiser contribution (the realiser's single grid build, indexed identically
    # to its domain / cost -- A007). For lead / follower this is the voice's
    # rhythm_grid (byte-identical); for a computed walking / filler grid (FD-10)
    # it is the heterogeneous attack grid.
    grids: list[list[GridPosition]] = [list(c.grid_positions) for c in contribs]
    onset_idx: list[dict[Fraction, int]] = [
        {gp.onset: j for j, gp in enumerate(grids[i])} for i in range(k)
    ]
    merged: list[Fraction] = sorted(set().union(*[set(d) for d in onset_idx]))
    n: int = len(merged)
    assert all(merged[0] == grids[i][0].onset for i in range(k)), (
        "every voice must open on the merged grid's first onset"
    )
    assert all(grids[i][0].is_knot for i in range(k)), (
        "every voice's first grid position must be a knot (the seed vertical)"
    )
    beat: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    # (legal pls, soft-knot anchor) per cell come from each realiser's domain --
    # the same `_joint_legal_anchor` output the joint solve used to compute here.
    # The cadence final pl is folded into each voice's realiser cost.
    legals: list[list[tuple[int, ...]]] = [
        [cell.legal_pls for cell in contribs[i].domain] for i in range(k)
    ]
    anchors: list[list[int | None]] = [
        [cell.anchor for cell in contribs[i].domain] for i in range(k)
    ]

    ods: list[int] = [v.opening_degree for v in voices]
    bases: list[int] = [v.base_pos for v in voices]
    pulls: list[float] = [v.knot_pull for v in voices]
    # Termination targets: a hard last knot pins the voice's final pl; a soft
    # last knot is steered by its pull, not pinned (the cadence pull itself is
    # folded into the realiser cost). Same rule as each voice's realiser
    # final_pl, used here only to bias the final-state choice.
    finals: list[int | None] = [
        None if voices[i].knot_soft_last and voices[i].knot_window > 0
        else (voices[i].final_pl if voices[i].final_pl is not None
              else grids[i][-1].knot_pl)
        for i in range(k)
    ]

    n_minus1: int = max(n - 1, 1)

    seeds: list[int] = [grids[i][0].knot_pl for i in range(k)]
    assert all(s is not None for s in seeds), "every voice must open on a knot"
    seed: JointState = tuple(x for s in seeds for x in (s, s))

    cost_map: list[dict[JointState, float]] = [{} for _ in range(n)]
    pred_map: list[dict[JointState, JointState | None]] = [{} for _ in range(n)]
    cost_map[0][seed] = 0.0
    pred_map[0][seed] = None

    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )

    for p in range(1, n):
        o: Fraction = merged[p]
        bs: str = beat[p]
        prev_bs: str = beat[p - 1]
        phrase_frac: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * (p / n_minus1)
        )
        phrase_frac_prev: float = phrase_position_start + (
            (phrase_position_end - phrase_position_start) * ((p - 1) / n_minus1)
        )

        idx: list[int | None] = [onset_idx[i].get(o) for i in range(k)]
        att: list[bool] = [idx[i] is not None for i in range(k)]
        pp_real: list[bool] = [att[i] and idx[i] >= 2 for i in range(k)]
        cand_base: list[tuple[int, ...] | None] = [
            legals[i][idx[i]] if att[i] else None for i in range(k)
        ]
        anchor_p: list[int | None] = [
            anchors[i][idx[i]] if att[i] else None for i in range(k)
        ]

        curr_cost: dict[JointState, float] = {}
        curr_pred: dict[JointState, JointState | None] = {}

        # Per-column memo of each voice's melodic cost. `_voice_melodic_cost`
        # is pure and, within a column, depends only on that voice's own
        # (prev_prev, prev, curr) pitch levels. But the product(*cands) walk
        # revisits a voice's (pp, pv, cc) once per COMBINATION of the other
        # voices' candidates, so the same value is paid for ~domain^(K-1) times.
        # The memo returns the IDENTICAL float at the IDENTICAL accumulation
        # point, so the solved path is byte-identical -- the same memo that
        # cut solve_episode_pair's self-time, lifted to K voices.
        vmc_memo: dict[tuple[int, int, int, int], float] = {}

        for st, base_cost in cost_map[p - 1].items():
            pv: list[int] = [st[2 * i + 1] for i in range(k)]
            pp: list[int] = [st[2 * i] for i in range(k)]
            cands: list[tuple[int, ...] | list[int]] = [
                cand_base[i] if att[i] else [pv[i]] for i in range(k)
            ]
            pv_deg: list[int] = [
                _pl_to_degree(pl=pv[i], opening_degree=ods[i]) for i in range(k)
            ]

            for combo in product(*cands):
                # --- HARD: anti-stasis / suspension license (per voice) ---
                vetoed: bool = False
                susp_chain: float = 0.0
                for i in range(k):
                    if not att[i]:
                        continue
                    # Suspension resolution: a voice that repeated last attack
                    # (it suspended) may only step down now (R015).
                    if pp_real[i] and pp[i] == pv[i] and combo[i] != pv[i] - 1:
                        vetoed = True
                        break
                    if combo[i] != pv[i]:
                        continue
                    # A repeat is admitted only as a licensed suspension: a
                    # strong beat in the suspension zone, dissonant against at
                    # least one other sounding voice, not already chained.
                    if not (bs == "strong" and phrase_frac >= cfg.suspension_zone_onset):
                        vetoed = True
                        break
                    if pp_real[i] and pp[i] == pv[i]:
                        vetoed = True
                        break
                    deg_i: int = pv_deg[i]
                    diss_any: bool = False
                    for j in range(k):
                        if j == i:
                            continue
                        deg_j: int = _pl_to_degree(pl=combo[j], opening_degree=ods[j])
                        r_i: int = bases[i] + combo[i]
                        r_j: int = bases[j] + combo[j]
                        up_d, lo_d = (deg_i, deg_j) if r_i >= r_j else (deg_j, deg_i)
                        if (
                            frozenset({deg_i, deg_j}) in tritone_set
                            or (up_d - lo_d) % 7 not in CONSONANT_INTERVAL_CLASSES
                        ):
                            diss_any = True
                            break
                    if not diss_any:
                        vetoed = True
                        break
                    if pp_real[i] and pp[i] == pv[i] + 1:
                        susp_chain += cfg.suspension_chain_reward
                if vetoed:
                    continue

                r_now: list[int] = [bases[i] + combo[i] for i in range(k)]
                r_prev: list[int] = [bases[i] + pv[i] for i in range(k)]
                degs_now: list[int] = [
                    _pl_to_degree(pl=combo[i], opening_degree=ods[i]) for i in range(k)
                ]

                # --- HARD: spacing ceiling between adjacent voices (realised) ---
                order: list[int] = sorted(range(k), key=lambda i: r_now[i])
                for a, b in zip(order, order[1:]):
                    if r_now[b] - r_now[a] > cfg.max_spacing:
                        vetoed = True
                        break
                if vetoed:
                    continue

                # --- HARD: all-pair parallel-perfect (HC3) and HC6 ---
                for a in range(k):
                    for b in range(a + 1, k):
                        a_dir: int = combo[a] - pv[a]
                        b_dir: int = combo[b] - pv[b]
                        if a_dir == 0 or b_dir == 0:
                            continue
                        if (a_dir > 0) != (b_dir > 0):
                            continue
                        if r_now[a] >= r_now[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        prev_iv: int = (
                            _pl_to_degree(pl=pv[up], opening_degree=ods[up])
                            - _pl_to_degree(pl=pv[lo], opening_degree=ods[lo])
                        ) % 7
                        curr_iv: int = (degs_now[up] - degs_now[lo]) % 7
                        if (
                            prev_iv in PERFECT_INTERVAL_CLASSES
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                            and prev_iv == curr_iv
                        ):
                            vetoed = True
                            break
                        if (
                            abs(a_dir) >= 2 and abs(b_dir) >= 2
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                        ):
                            vetoed = True
                            break
                    if vetoed:
                        break
                if vetoed:
                    continue

                # --- HARD: pre-cadential strong-beat dissonance (R015, D012
                # cadence-scoped) on the departed vertical, over all pairs. The
                # dissonance must be provably unprepared: a resolver (an
                # attacking voice in the pair) with a known approach must treat
                # it (suspension / accented passing), else it is vetoed. When no
                # attacker has an in-solve approach the preparation is
                # cross-boundary and the vertical is not provably unprepared. ---
                if prev_bs == "strong" and phrase_frac_prev >= cfg.cadence_onset:
                    for a in range(k):
                        for b in range(a + 1, k):
                            if r_prev[a] >= r_prev[b]:
                                up, lo = a, b
                            else:
                                up, lo = b, a
                            up_pd: int = _pl_to_degree(pl=pv[up], opening_degree=ods[up])
                            lo_pd: int = _pl_to_degree(pl=pv[lo], opening_degree=ods[lo])
                            if not _vertical_dissonant(up_pd, lo_pd, mode):
                                continue
                            approach_known: bool = False
                            treated: bool = False
                            for v_idx in (a, b):
                                if not att[v_idx]:
                                    continue
                                if pp_real[v_idx]:
                                    approach_known = True
                                if _dissonance_treated(
                                    approach_pl=(pp[v_idx] if pp_real[v_idx] else None),
                                    voice_pl=pv[v_idx], departure_pl=combo[v_idx],
                                ):
                                    treated = True
                            if approach_known and not treated:
                                vetoed = True
                                break
                        if vetoed:
                            break
                    if vetoed:
                        continue

                # === SOFT COSTS ===
                c: float = base_cost + susp_chain

                # Soft-knot pull (#0054): a deviating soft knot pays toward its
                # skeleton pitch.
                for i in range(k):
                    if anchor_p[i] is not None and combo[i] != anchor_p[i]:
                        c += pulls[i] * abs(combo[i] - anchor_p[i])

                # Each attacking voice's full melodic cost (the consolidated
                # follower-path cost — every co-equal voice pays it).
                for i in range(k):
                    if not att[i]:
                        continue
                    vkey: tuple[int, int, int, int] = (i, pp[i], pv[i], combo[i])
                    vmc: float | None = vmc_memo.get(vkey)
                    if vmc is None:
                        # The voice's function realiser owns this melodic cost
                        # (F4a). `lead` -> ThematicCost, which delegates to
                        # `_voice_melodic_cost` with these exact arguments, so
                        # the value is byte-identical to the inlined call.
                        vmc = contribs[i].cost(
                            grid_index=idx[i],
                            prev_prev_pl=(pp[i] if pp_real[i] else None),
                            prev_pl=pv[i], curr_pl=combo[i],
                            beat=bs, phrase_frac=phrase_frac,
                        )
                        vmc_memo[vkey] = vmc
                    c += vmc

                # Pairwise costs on the realised vertical, summed over all pairs.
                # Spacing is adjacent-only (handled inside via realised order
                # being irrelevant to the soft curve — every pair's distance is
                # priced, but the hard ceiling above already bounds non-adjacent
                # pairs; the soft spacing curve on a wide soprano-bass pair adds
                # only the benign "wide" term, matching the pair solve's single
                # pairing being the adjacent one).
                for a in range(k):
                    for b in range(a + 1, k):
                        if r_now[a] >= r_now[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        up_cd: int = degs_now[up]
                        lo_cd: int = degs_now[lo]
                        curr_iv2: int = (up_cd - lo_cd) % 7
                        a_dir2: int = combo[a] - pv[a]
                        b_dir2: int = combo[b] - pv[b]

                        c += motion_cost(
                            prev_follower_pl=pv[b], curr_follower_pl=combo[b],
                            prev_leader_pl=pv[a], curr_leader_pl=combo[a], config=cfg,
                        )
                        if (
                            a_dir2 != 0 and b_dir2 != 0 and (a_dir2 > 0) == (b_dir2 > 0)
                            and curr_iv2 in PERFECT_INTERVAL_CLASSES
                        ):
                            c += cfg.direct_perfect_cost
                        if bs == "strong" and curr_iv2 in PERFECT_INTERVAL_CLASSES:
                            c += cfg.perfect_on_strong_cost

                # Spacing soft cost: adjacent realised pairs only.
                for a, b in zip(order, order[1:]):
                    c += spacing_cost(
                        follower_pl=r_now[b], leader_pl=r_now[a], config=cfg,
                    )

                # Voice crossing: nominal order is the contract (a above b for
                # a < b); cost when the realised register inverts it (#0059).
                for a in range(k):
                    for b in range(a + 1, k):
                        c += voice_crossing_cost(
                            follower_pl=r_now[b], leader_pl=r_now[a],
                            is_above=True, config=cfg,
                        )

                # Dissonance soft cost on the departed vertical (oriented),
                # attributed once per pair to a resolving attacker.
                for a in range(k):
                    for b in range(a + 1, k):
                        resolver: int | None = (
                            a if att[a] else (b if att[b] else None)
                        )
                        if resolver is None:
                            continue
                        if r_prev[a] >= r_prev[b]:
                            up, lo = a, b
                        else:
                            up, lo = b, a
                        c += _pair_dissonance_cost(
                            upper_degree=_pl_to_degree(pl=pv[up], opening_degree=ods[up]),
                            lower_degree=_pl_to_degree(pl=pv[lo], opening_degree=ods[lo]),
                            beat_strength=prev_bs,
                            approach_pl=(pp[resolver] if pp_real[resolver] else None),
                            voice_pl=pv[resolver], departure_pl=combo[resolver],
                            mode=mode, config=cfg,
                        )

                ns: JointState = tuple(
                    x
                    for i in range(k)
                    for x in ((pv[i], combo[i]) if att[i] else (pp[i], pv[i]))
                )
                if ns not in curr_cost or c < curr_cost[ns]:
                    curr_cost[ns] = c
                    curr_pred[ns] = st

        if len(curr_cost) > cfg.beam_width:
            top = sorted(curr_cost.items(), key=lambda x: x[1])[:cfg.beam_width]
            curr_cost = {s: cc for s, cc in top}
            curr_pred = {s: curr_pred[s] for s, _cc in top}

        if not curr_cost:
            if debug_label is not None:
                _dbg(
                    f"{debug_label}: joint DP died at merged pos {p} onset={o} "
                    f"beat={bs} att={att} prev_states={len(cost_map[p - 1])}"
                )
            return None
        cost_map[p] = curr_cost
        pred_map[p] = curr_pred

    # Termination: prefer states matching every voice's final pl (a hard last
    # knot); relax to lowest cost when no state matches (soft-last voices).
    def _pick(require_final: bool) -> JointState | None:
        chosen: JointState | None = None
        lo_c: float = INF
        for st, cc in cost_map[n - 1].items():
            if require_final and any(
                finals[i] is not None and st[2 * i + 1] != finals[i]
                for i in range(k)
            ):
                continue
            if cc < lo_c:
                lo_c = cc
                chosen = st
        return chosen

    best: JointState | None = _pick(require_final=True) or _pick(require_final=False)
    if best is None:
        return None
    best_cost: float = cost_map[n - 1][best]

    path: list[JointState] = [best]
    for p in range(n - 1, 0, -1):
        pr: JointState | None = pred_map[p].get(path[-1])
        assert pr is not None, f"joint backtrack failed at merged position {p}"
        path.append(pr)
    path.reverse()

    results: list[SolverResult] = []
    for i in range(k):
        pls_by_onset: dict[Fraction, int] = {
            merged[p]: st[2 * i + 1] for p, st in enumerate(path)
        }
        pls: list[int] = [pls_by_onset[gp.onset] for gp in grids[i]]
        degs: list[int] = [
            _pl_to_degree(pl=pl, opening_degree=ods[i]) for pl in pls
        ]
        results.append(SolverResult(
            degrees=tuple(degs), pitch_levels=tuple(pls),
            total_cost=best_cost, cost_breakdown=tuple({} for _ in pls),
            # The voice's realised attack grid (the realiser's own), so the
            # caller renders a computed walking / filler grid (FD-10) at its
            # true onsets. Homogeneous lead -> this IS the input grid.
            grid=contribs[i].grid,
        ))
    return tuple(results)
