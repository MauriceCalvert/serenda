"""The two-voice episode pair solve (`solve_episode_pair`).

It co-optimises both voices on the merged attack grid, so the hard parallel /
strong-beat-dissonance vetoes fire on the TRUE realised vertical (D013, A005).
The pairwise orientation frame (lower->upper, register-aware #0059) genuinely
differs from the single-voice leader path in `solver_path`, so those forks are
NOT unified; the SAFE half -- each voice's voice-internal melodic cost -- is
unified through `_voice_melodic_cost`, which calls the shared `solver_costs`
functions (the same source of truth the single-voice reference uses).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import TYPE_CHECKING

from checker.piece_checker import is_parallel_perfect_pair
from theory.harmony import diatonic_pos_to_midi
from theory.metre import beat_length
from theory.sg_constants import CONSONANT_INTERVAL_CLASSES

from episode.solver_infeasibility import SolveDeath, VoiceAtDeath, solve_death, sounding
from episode.solver_pinning import pinned_restrike_mask, softened_knots
from episode.solver_pair_distinct import collides, oriented
from episode.voice_leading import is_crossed
from episode.solver_constraints import (
    _dissonance_treated,
    _pair_dissonance_cost,
    _vertical_dissonant,
)
from episode.solver_costs import (
    beat_octave_term,
    chord_tone_cost,
    contour_cost,
    leap_recovery_cost,
    melodic_tritone_penalty,
    motion_cost,
    phrase_position_cost,
    pitch_return_cost,
    spacing_cost,
    step_cost,
    zigzag_cost,
)
from episode.solver_types import (
    INF,
    PERFECT_INTERVAL_CLASSES,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    EpisodeKnot,
    GridPosition,
    PairState,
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
    """What the joint solve's final vertical must not move badly into, for the
    boundary veto (#0023, prevention at source) -- the per-rep solve's one blind
    spot, since what follows is fixed and outside rep N's grid. ONE of two:

    - the next repetition's pinned opening (`next_leader_midi`, `next_follower_midi`):
      the solve rejects a final vertical whose realised motion into it forms a
      parallel perfect. The follower's soft last knot guarantees a non-paralleling
      final vertical exists.
    - the ENTRY SEAM (`seam`, fingerprints W1 S4.7c): at a last repetition abutting the
      next stamp, the entry-seam law as a predicate on the (leader, follower) last notes,
      each its (natural MIDI, onset) -- `episode.render_entry_seam.entry_seam_rule`, which
      carries the #0008 parallel veto and the melody into the stamp together.

    MIDI is computed via the same (base_pos + pl) realisation the renderer uses, so
    the check sees the pitches that will actually sound."""
    leader_base_pos: int
    follower_base_pos: int
    root_pc: int
    scale: tuple[int, ...]
    next_leader_midi: int | None = None
    next_follower_midi: int | None = None
    seam: Callable[[tuple[int, Fraction], tuple[int, Fraction]], bool] | None = None

    def __post_init__(self) -> None:
        opening: bool = self.next_leader_midi is not None and self.next_follower_midi is not None
        assert opening != (self.seam is not None), (
            "a PairBoundary is EITHER the next repetition's opening (both next_*_midi) OR the "
            "entry-seam law (seam), never both and never neither")


def solve_episode_pair(
    leader: PairVoiceInput,
    follower: PairVoiceInput,
    metre: tuple[int, int],
    mode: str,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    config: SolverConfig | None = None,
    boundary: PairBoundary | None = None,
    infeasible_out: list[SolveDeath] | None = None,
    enforce_no_cross: bool = True,
    collision_beats: int | None = None,
) -> tuple[SolverResult, SolverResult] | None:
    """Co-optimise both episode voices on the merged grid.

    Returns (leader_result, follower_result) sampled at each voice's OWN
    grid, or None when the hard constraints admit no path -- a pinned-knot
    conflict the planner must resolve (#0054). The melodic costs of each
    voice fire at that voice's attacks; the pairwise costs and the hard
    parallel / strong-beat-dissonance vetoes fire on the realised vertical at
    every merged position. The one pairwise price that looks further back is
    the W4 beat octave (`solver_costs_beat.beat_octave_term`): at every beat,
    attacked or sustained across, it compares the vertical with the previous
    BEAT's, which may lie several merged onsets back, read along the
    backpointers into the state extended.

    The follower is the voice licensed to suspend (a repeated pitch into a
    dissonant strong beat that then resolves down by step); the leader, like
    a cantus, may never repeat -- save a re-strike its own skeleton pins on two
    adjacent hard knots, which it has no alternative to (#0377,
    `solver_pinning`). The dissonance at a departed vertical is
    attributed to whichever voice attacks next (the resolver).

    `enforce_no_cross` (default True, keyboard) prunes every crossed vertical
    as an infeasible DP state, so the co-solve routes to a non-crossing path
    when one exists -- steering, not repair (L030). The SEED vertical, both
    lines' pinned first knots, has no path to steer to, so a crossed seed
    refuses the solve outright (`_crossed_seed_death`). It is threaded False from a
    distinct-body consort caller, where register inversion between independent
    instruments is idiomatic and must not be vetoed.

    A DISTINCT pair (stage M4, `episode.solver_pair_distinct`; *collision_beats* its
    formation's `collision_max_beats`, given exactly when `enforce_no_cross` is False):
    each vertical is oriented by its own sounding pitch levels (A1), crossing carries
    no price (A2: L004, distinct bodies cross freely), and a COLLISION -- a joint
    attack in unison after a joint unison, or a unison held past the bound -- is
    PRICED, never pruned (operator ruling 2026-10-07: the checker's part_collision is a
    WARNING, so a generator pays for it): `part_collision_cost` per colliding vertical,
    above every other term, and counted on the path. The pick reads only the end states
    whose path carries the fewest, and the result reports them (`SolverResult.priced`)
    so the caller's search ranks fewest first.
    """
    assert (collision_beats is not None) == (not enforce_no_cross), (
        f"solve_episode_pair: a distinct pair (enforce_no_cross False) carries its formation's "
        f"collision bound and a shared pair none; got enforce_no_cross={enforce_no_cross}, "
        f"collision_beats={collision_beats} (render_repetition_solve threads both from the pair's bodies)")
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
    # Where the solve stops sounding -- the earlier of the two voices' last note ends, read off
    # the grids' own durations: the last merged position's span, for the W4 beat octave.
    end: Fraction = min(l_grid_pos[-1].onset + l_grid_pos[-1].duration,
                        f_grid_pos[-1].onset + f_grid_pos[-1].duration)
    beat: list[str] = [classify_beat(onset=o, metre=metre) for o in merged]

    def _voice_legal(
        grid_pos: list[GridPosition], lo: int, hi: int, window: int,
        soft_last: bool, comp_low: int | None, comp_high: int | None,
        allowed: frozenset[int] | None,
    ) -> tuple[list[list[int]], list[int | None], tuple[bool, ...]]:
        """Per-grid-index (legal pls, knot anchor, pinned re-strike). A non-knot
        ranges freely WITHIN the voice's capability (#0111 Stage 2.1 -- an
        out-of-compass figure is never produced, D010 prevent); a knot is the
        singleton skeleton pl -- except a soft knot (window > 0) which may deviate
        within +/-window (capability-filtered) and pays the knot_pull toward its
        anchor (#0054). Interior knots are soft; the last knot is soft only when
        soft_last; the first knot (the seed) is always the hard anchor. A HARD
        knot is left at its skeleton pl even off-compass (the skeleton must
        render, D015); the register authority seats it -- a residual off-compass
        hard knot surfaces as a checker fault, not papered over here.

        The third element marks a re-strike the voice's SKELETON pins (#0377,
        `solver_pinning`): two adjacent hard knots on one pitch level. The
        anti-stasis tests (the leader repeat; the follower's licence and its R015
        step-down) yield there, and only there. It is read off the anchors this
        function records -- an anchor exactly where it softened a knot -- so it
        cannot drift from the candidate lists. Both production callers solve the
        leader with hard knots and the follower with a window and a soft last
        knot, so in practice only the leader is ever pinned."""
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
        return legal, anchor, pinned_restrike_mask(
            grid=grid_pos, soft_knots=softened_knots(anchors=anchor))

    l_legal, l_anchor, l_pinned = _voice_legal(
        l_grid_pos, l_low, l_high, leader.knot_window, leader.knot_soft_last,
        leader.comp_pl_low, leader.comp_pl_high, leader.allowed_pls,
    )
    f_legal, f_anchor, f_pinned = _voice_legal(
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

    # Seed: both voices attack the first onset (both knots).
    l_seed: int = l_grid_pos[0].knot_pl
    f_seed: int = f_grid_pos[0].knot_pl
    assert l_seed is not None and f_seed is not None
    seed: PairState = (l_seed, l_seed, f_seed, f_seed)
    seed_death: SolveDeath | None = _crossed_seed_death(
        leader=leader, l_seed=l_seed, f_seed=f_seed, reg_off=reg_off,
        onset=merged[0], beat=beat[0], enforce_no_cross=enforce_no_cross,
    )
    if seed_death is not None and infeasible_out is not None:
        infeasible_out.append(seed_death)
    if seed_death is not None:
        return None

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

    # The distinct pair's collision steering reads which merged positions both voices attack, and its bound.
    joint: list[bool] = [o in l_onset_idx and o in f_onset_idx for o in merged]
    held_limit: Fraction = beat_length(metre=metre) * (collision_beats or 0)
    cost_map: list[dict[PairState, float]] = [{} for _ in range(n)]
    pred_map: list[dict[PairState, PairState | None]] = [{} for _ in range(n)]
    # The PRICED texture faults on each state's best path (SolverResult.priced): the pick ranks fewest first.
    hit_map: list[dict[PairState, int]] = [{} for _ in range(n)]
    cost_map[0][seed] = 0.0
    pred_map[0][seed] = None
    hit_map[0][seed] = 0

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
        curr_hit: dict[PairState, int] = {}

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
        geom_memo: dict[tuple[int, int], float] = {}
        # Per-column veto census (D003, #0377): how many transitions each hard constraint
        # rejected here, reported only if this column empties (solver_infeasibility). A
        # transition counts against the first veto that fires; counting never feeds a veto,
        # cost or choice, so the solved path is byte-identical.
        n_spacing: int = 0
        n_unison: int = 0
        n_crossing: int = 0
        n_leader_repeat: int = 0
        n_follower_repeat: int = 0
        n_resolution: int = 0
        n_parallel: int = 0
        n_similar: int = 0
        n_cadence: int = 0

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

                    # --- HARD: spacing ceiling (HC2, #0059) + temporal
                    # non-crossing (L004/#0318) + non-UNISON (L004/#0325). Register
                    # distance in the realised frame; a crossed OR unison vertical is
                    # infeasible on a shared-body keyboard pair -- pruning the DP
                    # state lets the co-solve steer to a separated path if one exists
                    # (not repair, L030). is_crossed excludes equality by design, so
                    # a bare unison (l_c == f_c_reg) survives it and is pruned here in
                    # its own right: the two voices collapsing onto one pitch is the
                    # same two-voice-texture loss the crossing veto forbids. Both arms
                    # are inert for a consort (enforce_no_cross=False), matching the
                    # body-scoped checker (a distinct-body unison is not gated).
                    # The three arms are evaluated in the original short-circuit order
                    # (spacing, unison, crossing) and each counts its own veto for the
                    # death report.
                    f_c_reg: int = f_c + reg_off
                    if abs(l_c - f_c_reg) > cfg.max_spacing:
                        n_spacing += 1
                        continue
                    if enforce_no_cross and l_c == f_c_reg:
                        n_unison += 1
                        continue
                    if enforce_no_cross and is_crossed(
                        pos=l_c, other_pos=f_c_reg, pos_is_above=leader.is_above,
                    ):
                        n_crossing += 1
                        continue
                    # A distinct pair's COLLISION is priced, never pruned (operator ruling 2026-10-07; the
                    # checker's part_collision is a WARNING): counted on the path and paid below.
                    collided: bool = not enforce_no_cross and collides(
                        p=p, state=st, unison_now=l_c == f_c_reg, joint_now=l_att and f_att,
                        onsets=merged, joint=joint, reg_off=reg_off, pred_map=pred_map,
                        held_limit=held_limit,
                    )

                    f_c_deg: int = f_deg[f_c]

                    # Oriented vertical (lower voice up): consonance/perfect
                    # class is direction-sensitive, so measure from whichever
                    # voice is the register bass to the voice above it. On a
                    # shared pair the leader's register contract (is_above)
                    # fixes the order (its crossed states are pruned above); on a
                    # distinct pair each vertical by its own sounding pitches (M4 A1).
                    if not enforce_no_cross:
                        up_c_deg, lo_c_deg = oriented(
                            leader_deg=l_c_deg, follower_deg=f_c_deg, leader_pl=l_c,
                            follower_pl_reg=f_c_reg, leader_above=leader.is_above)
                        up_pv_deg, lo_pv_deg = oriented(
                            leader_deg=l_pv_deg, follower_deg=f_pv_deg, leader_pl=l_pv,
                            follower_pl_reg=f_pv + reg_off, leader_above=leader.is_above)
                    elif leader.is_above:
                        up_c_deg, lo_c_deg = l_c_deg, f_c_deg
                        up_pv_deg, lo_pv_deg = l_pv_deg, f_pv_deg
                    else:
                        up_c_deg, lo_c_deg = f_c_deg, l_c_deg
                        up_pv_deg, lo_pv_deg = f_pv_deg, l_pv_deg
                    curr_iv: int = (up_c_deg - lo_c_deg) % 7

                    # --- HARD: anti-stasis / suspension license ---
                    # Leader, like a cantus, may never repeat its sounding
                    # pitch on an attack -- unless its skeleton PINS the
                    # re-strike (#0377): at two adjacent hard knots on one
                    # level the leader's only candidate is that level and
                    # every state already sounds it, so the veto could only
                    # refuse the subject's own material. The follower's
                    # licence test yields to its own pin the same way.
                    if l_att and l_c == l_pv and not l_pinned[l_i]:
                        n_leader_repeat += 1
                        continue
                    f_repeat: bool = f_att and f_c == f_pv and not f_pinned[f_i]
                    susp_chain: float = 0.0
                    if f_repeat:
                        licensed: bool = (
                            bs == "strong"
                            and phrase_frac >= cfg.suspension_zone_onset
                            and (not f_pp_real or f_pp != f_pv)
                            and _vertical_dissonant(up_c_deg, lo_c_deg, mode)
                        )
                        if not licensed:
                            n_follower_repeat += 1
                            continue
                        if f_pp_real and f_pp == f_pv + 1:
                            susp_chain = cfg.suspension_chain_reward
                    # Suspension resolution: after a licensed follower repeat
                    # (its previous two attacks equal), the only legal next
                    # follower move is a step down (R015). A repeat the
                    # follower's skeleton PINNED (#0377) prepared no
                    # suspension, so nothing is resolved after it.
                    if (
                        f_att and f_pp_real and f_pp == f_pv
                        and f_c != f_pv - 1 and not f_pinned[f_i - 1]
                    ):
                        n_resolution += 1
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
                            n_parallel += 1
                            continue
                        # HC6: similar-motion leaps into a perfect consonance
                        if (
                            (f_dir > 0) == (l_dir > 0)
                            and abs(f_dir) >= 2 and abs(l_dir) >= 2
                            and curr_iv in PERFECT_INTERVAL_CLASSES
                        ):
                            n_similar += 1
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
                            n_cadence += 1
                            continue

                    # === SOFT COSTS ===
                    c: float = base_cost + susp_chain + (cfg.part_collision_cost if collided else 0.0)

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
                    # Spacing depends only on the realised candidate pair; memoised.
                    # (No crossing price: a shared pair's crossed states are pruned
                    # above, where it was provably 0, and a distinct pair crosses
                    # freely -- M4 A2, L004.)
                    gkey: tuple[int, int] = (l_c, f_c)
                    geom: float | None = geom_memo.get(gkey)
                    if geom is None:
                        geom = spacing_cost(follower_pl=f_c_reg, leader_pl=l_c, config=cfg)
                        geom_memo[gkey] = geom
                    c += geom
                    # Perfect consonance on a strong beat (soft taste cost), plus the W4
                    # beat-octave price: an octave/unison on consecutive BEATS (the one beat
                    # model, never classify_beat's strong ones) with a voice moving between
                    # them, priced at the position whose span holds the beat (attacked or
                    # sustained across), the previous beat read back along pred_map. Folded into
                    # ONE statement so the term guards itself; when it is 0.0 the sum is identical.
                    c += (
                        cfg.perfect_on_strong_cost
                        if bs == "strong" and curr_iv in PERFECT_INTERVAL_CLASSES else 0.0
                    ) + beat_octave_term(
                        metre=metre, onsets=merged, p=p, end=end, state=st, pred_map=pred_map,
                        leader_pl=l_c, follower_pl=f_c, leader_degrees=l_deg,
                        follower_degrees=f_deg, config=cfg,
                    )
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
                        curr_hit[ns] = hit_map[p - 1][st] + collided

        # Beam prune
        if len(curr_cost) > cfg.beam_width:
            top = sorted(curr_cost.items(), key=lambda x: x[1])[:cfg.beam_width]
            curr_cost = {s: cc for s, cc in top}
            curr_pred = {s: curr_pred[s] for s, _cc in top}
            curr_hit = {s: curr_hit[s] for s, _cc in top}

        if not curr_cost:
            # Where the search emptied and what emptied it (D003, #0377), for the caller's
            # refusal: each voice's candidates here and what the surviving states sounded.
            if infeasible_out is not None:
                infeasible_out.append(solve_death(
                    onset=o, beat=bs, states=len(cost_map[p - 1]),
                    voices=(
                        VoiceAtDeath(
                            attacks=l_att, candidates=tuple(l_cands_base) if l_att else (),
                            sounding=sounding(cost_map[p - 1], 1)),
                        VoiceAtDeath(
                            attacks=f_att, candidates=tuple(f_cands_base) if f_att else (),
                            sounding=sounding(cost_map[p - 1], 3)),
                    ),
                    spacing=n_spacing, unison=n_unison, crossing=n_crossing,
                    leader_repeat=n_leader_repeat, follower_repeat=n_follower_repeat,
                    suspension_resolution=n_resolution, parallel_perfect=n_parallel,
                    similar_leap_to_perfect=n_similar, cadence_dissonance=n_cadence,
                ))
            return None
        cost_map[p] = curr_cost
        pred_map[p] = curr_pred
        hit_map[p] = curr_hit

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
        if boundary.seam is not None:
            return boundary.seam((last_l, l_grid_pos[-1].onset), (last_f, f_grid_pos[-1].onset))
        return not is_parallel_perfect_pair(
            a1=last_l, b1=last_f,
            a2=boundary.next_leader_midi, b2=boundary.next_follower_midi,
        )

    # A priced texture fault outranks every termination preference: the pick reads only the end states whose path
    # carries the fewest (0 wherever an unpriced path survives, so a clean solve picks exactly as the veto did).
    fewest: int = min(hit_map[n - 1].values())

    def _pick(require_final: bool, require_boundary: bool) -> PairState | None:
        chosen: PairState | None = None
        lo: float = INF
        for st, c in cost_map[n - 1].items():
            if hit_map[n - 1][st] > fewest:
                continue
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
        total_cost=best_cost, cost_breakdown=tuple({} for _ in l_pls), priced=fewest,
    )
    follower_result: SolverResult = SolverResult(
        degrees=tuple(f_degs), pitch_levels=tuple(f_pls),
        total_cost=best_cost, cost_breakdown=tuple({} for _ in f_pls), priced=fewest,
    )

    return (leader_result, follower_result)


def _crossed_seed_death(
    *,
    leader: PairVoiceInput,
    l_seed: int,
    f_seed: int,
    reg_off: int,
    onset: Fraction,
    beat: str,
    enforce_no_cross: bool,
) -> SolveDeath | None:
    """The death of a solve whose SEED vertical is crossed, or None when it is not.

    The walk's non-crossing veto prunes a crossed TRANSITION, so it starts at the second merged
    onset: the seed -- both lines' first knot, each a hard pin -- was never tested, and a crossed
    seed was realised as it stood, although the follower's pre-seat
    (`render_repetition_lines._seed_uncross`) leaves exactly such a residual crossing to this veto;
    the emit gate caught the result (`render_finalise._assert_no_episode_crossing`, duetto Dm/1030
    bar 8) and refused the whole piece. A seed has
    no alternative candidate to steer to, so the veto here is a refusal of this solve -- the
    transform back-off then tries its other pair, and a rep no pair realises is rejected naming
    this death. Crossing only: a seed UNISON is not a crossing (`is_crossed`), the emit gate
    passes it, and the checker grades it a warning (#0325); refusing it here would refuse pieces
    that compose, a different contract from the steering unison veto of the walk."""
    crossed: bool = enforce_no_cross and is_crossed(
        pos=l_seed, other_pos=f_seed + reg_off, pos_is_above=leader.is_above,
    )
    if not crossed:
        return None
    return solve_death(
        onset=onset, beat=beat, states=0,
        voices=(VoiceAtDeath(attacks=True, candidates=(l_seed,), sounding=()),
                VoiceAtDeath(attacks=True, candidates=(f_seed,), sounding=())),
        crossing=1,
    )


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
    pv -> cc. The SAME melodic source of truth `transition_cost` assembles --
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
