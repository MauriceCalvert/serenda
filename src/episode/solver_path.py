"""Single-voice diatonic second-order pathfinder.

`solve_episode_voice` optimises ONE voice against an ordered tuple of frozen
neighbours (the two-voice follower lifts to a single reg_off==0 neighbour).
`_find_path` is its beam-search DP core. Pitch-class facts are folded over every
neighbour; register facts are measured against the ADJACENT ones only
(`solver_adjacency.adjacent_neighbours`).

`_find_path` deliberately INLINES the melodic soft-cost terms in its hot loop
(config hoisted to locals, abs unrolled, run_penalty dropped to cap the DP
state) as a performance contract -- the named functions in `solver_costs` are
the same arithmetic, and `tests/solver_cost_equivalence_test.py` proves the
inline expressions equal the shared functions across the input space, so the
two cannot silently drift. The byte-identity guard does not catch speed
regressions, hence the explicit inline + equivalence test rather than calling
the shared functions from the inner loop.
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES

from episode.solver_adjacency import adjacent_neighbours
from episode.solver_costs import melodic_tritone_penalty
from episode.solver_infeasibility import SolveDeath, VoiceAtDeath, solve_death, sounding
from episode.solver_path_history import closes_figure_loop_at, recent_pitch_levels, seeded_maps
from episode.solver_pinning import pinned_restrike_mask
from episode.solver_types import (
    INF,
    PERFECT_INTERVAL_CLASSES,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    EpisodeKnot,
    ExistingVoiceGrid,
    FrozenNeighbour,
    GridPosition,
    SolverConfig,
    SolverResult,
    State,
    _build_grid,
    _compute_contour_targets,
    _neighbour_from_existing,
    cap_filter_pls,
    load_solver_config,
)


def _spacing_cost(
    sp_d: int, sp_crit: int, sp_tight: int, sp_il: int, sp_ih: int,
    sp_wide: int, csp_crit: float, csp_tight: float, csp_wide: float,
    csp_extreme: float,
) -> float:
    """Piecewise vertical-spacing cost for a realised interval width *sp_d*
    (A001: early-return buckets, not an if/elif chain). The ideal band
    [sp_il, sp_ih] is free; tighter/wider bands ramp up; beyond sp_wide the
    extreme surcharge applies on top of the wide ramp."""
    if sp_d < sp_crit:
        return csp_crit * (sp_crit - sp_d) + csp_tight * (sp_tight - sp_crit)
    if sp_d < sp_tight:
        return csp_tight * (sp_tight - sp_d)
    if sp_d < sp_il:
        return 2.0 * (sp_il - sp_d)
    if sp_d <= sp_ih:
        return 0.0
    if sp_d <= sp_wide:
        return csp_wide * (sp_d - sp_ih)
    return csp_wide * (sp_wide - sp_ih) + csp_extreme * (sp_d - sp_wide)


def _find_path(
    grid: list[GridPosition],
    neighbours: tuple[FrozenNeighbour, ...],
    pl_low: int,
    pl_high: int,
    opening_degree: int,
    mode: str,
    contour_targets: list[int],
    figure_targets: list[int | None] | None,
    phrase_start: float,
    phrase_end: float,
    final_pl: int | None,
    config: SolverConfig,
    soft_first_window: int = 0,
    soft_last_window: int = 0,
    soft_last_pull: float = 0.0,
    oriented_intervals: bool = False,
    cadence_strong_consonance: bool = False,
    anti_planing_targets: list[int | None] | None = None,
    comp_pl_low: int | None = None,
    comp_pl_high: int | None = None,
    allowed_pls: frozenset[int] | None = None,
    infeasible_out: list[SolveDeath] | None = None,
    forbid_figure_loops: bool = False,
    history_gate: Callable[[list[int]], bool] | None = None,
    hard_chord_tones: list[bool] | None = None,
    free_repeats: bool = False,
    forbidden_degrees: list[frozenset[int]] | None = None,
    beat_octaves: list[bool] | None = None,
) -> SolverResult | None:
    n: int = len(grid)
    # Figure-loop veto (episode_renderer_v2.md S4.6a): with forbid_figure_loops a candidate that
    # would close three identical copies of a >2-pitch cell is refused, read back along the
    # backpointers (solver_path_history). Off by default, so every other solve is byte-identical.
    # Oriented interval classes (three_voice_texture.md T1b sub-step 3). The
    # legacy single-neighbour solve measures every vertical class as
    # (this_voice - neighbour) % 7, which is correct only when the neighbour is
    # BELOW (the two-voice follower convention). A middle voice has a neighbour
    # ABOVE it (an outer voice a fifth up reads as a "fourth", class 3, so its
    # parallel fifth slips past the perfect-class veto). When oriented_intervals
    # is set, each neighbour's class is measured lower->upper by its is_above,
    # matching solve_episode_pair. Off by default, so the legacy path (and a
    # below-neighbour, where oriented == legacy) is byte-identical.
    # Soft last knot (three_voice_texture.md T1b sub-step 3): a free computed
    # line (the layered middle voice) has no structural final pitch, only an
    # anchor it is pulled toward. When soft_last_window > 0 the final knot may
    # deviate up to that many diatonic steps from its anchor, paying
    # soft_last_pull per step, so the solver can close on a clean vertical
    # instead of failing on a pinned one -- the single-voice analogue of
    # solve_episode_pair's knot_soft_last. Zero (the default) keeps the final
    # knot a hard pin, byte-identical to the old behaviour.
    soft_last: bool = soft_last_window > 0 and n >= 2 and grid[-1].is_knot
    soft_last_anchor: int | None = grid[-1].knot_pl if soft_last else None
    # A re-strike the SKELETON pins (#0377, `solver_pinning`): two adjacent hard knots on one
    # pitch level. HC1 and the R015 resolution rule below read it and yield there, and only
    # there. The one knot this solve softens is the soft LAST knot (the window branch of
    # `legal_pls` below); every other knot's candidate set is the skeleton singleton.
    pinned: tuple[bool, ...] = pinned_restrike_mask(
        grid=grid, soft_knots=frozenset({n - 1}) if soft_last else frozenset(),
    )

    # Frozen multi-voice context (three_voice_texture.md T1b sub-step 2).
    # `neighbours` is empty for a solo line and a one-element tuple for the
    # two-voice case (where it is byte-identical to the old single
    # `ExistingVoiceGrid` path). Every PITCH-CLASS cost term folds over all
    # neighbours: a hard veto fires if ANY neighbour forbids the move, and the
    # soft costs sum each neighbour's contribution in tuple order. The three
    # REGISTER facts -- the spacing cost, the hard spacing ceiling and the
    # voice-crossing cost -- are measured against the ADJACENT neighbours only
    # (`solver_adjacency.adjacent_neighbours`, recomputed per grid position): a fold there
    # charges this voice for gaps it does not stand in, which is what pinned the
    # accompanied canon's free bass under its pair. Per-neighbour
    # frozen arrays are hoisted here, out of the hot loop. `nb_pre` resolves the
    # parallel-check pre-attack samples to the attack-sampled pls where a
    # neighbour gives none, so the inner loop reads one array unconditionally
    # (the #0023 realised-parallel leak fix, per neighbour).
    has_leader: bool = len(neighbours) > 0
    n_nb: int = len(neighbours)
    nb_pls: list[tuple[int, ...]] = [nb.pitch_levels for nb in neighbours]
    # Parallel-check "previous" source, read at index t: a neighbour's value at
    # the common offset just BEFORE this voice's attack. Where the neighbour
    # supplies pre_pitch_levels, that array already carries it; otherwise it is
    # the attack-sampled previous, so a one-step right shift puts pitch_levels
    # [t-1] at index t (index 0 is a never-read placeholder -- the parallel
    # block runs only for t >= 1).
    nb_pre: list[tuple[int, ...]] = [
        nb.pre_pitch_levels if nb.pre_pitch_levels is not None
        else (nb.pitch_levels[0],) + nb.pitch_levels[:-1]
        for nb in neighbours
    ]
    nb_lod1: list[int] = [nb.opening_degree - 1 for nb in neighbours]
    nb_above: list[bool] = [nb.is_above for nb in neighbours]
    nb_reg: list[int] = [nb.reg_off for nb in neighbours]

    # Precompute constants for the inner loop
    od_minus1: int = opening_degree - 1
    step_costs_tuple: tuple[float, ...] = config.step_costs
    step_costs_len: int = len(step_costs_tuple)
    cfg_leap_no_recovery: float = config.leap_no_recovery
    cfg_zigzag: float = config.zigzag_cost
    cfg_pitch_return: float = config.pitch_return_cost
    cfg_run_threshold: int = config.run_penalty_threshold
    cfg_run_per_step: float = config.run_penalty_per_step
    cfg_contour_per_step: float = config.contour_cost_per_step
    cfg_figure_target: float = config.figure_target_cost
    cfg_anti_planing: float = config.anti_planing_pull
    cfg_max_spacing: int = config.max_spacing
    cfg_beam_width: int = config.beam_width
    cfg_max_run: int = config.max_run
    cfg_contrary: float = config.contrary_bonus
    cfg_oblique: float = config.oblique_bonus
    cfg_similar: float = config.similar_penalty
    cfg_direct_perfect: float = config.direct_perfect_cost
    cfg_cadence_onset: float = config.cadence_onset
    cfg_cadence_bonus: float = config.cadence_bonus
    cfg_nct: float = config.non_chord_tone_cost
    cfg_lt_bonus: float = config.leading_tone_bonus
    cfg_perfect_strong: float = config.perfect_on_strong_cost
    cfg_beat_octave: float = config.beat_octave_cost
    cfg_vc_base: float = config.voice_crossing_base
    cfg_vc_per: float = config.voice_crossing_per_step
    cfg_forbidden: float = config.forbidden_degree_cost

    # Spacing config
    sp_crit: int = config.spacing_critical
    sp_tight: int = config.spacing_tight
    sp_il: int = config.ideal_spacing_low
    sp_ih: int = config.ideal_spacing_high
    sp_wide: int = config.spacing_wide
    csp_crit: float = config.cost_spacing_critical
    csp_tight: float = config.cost_spacing_tight
    csp_wide: float = config.cost_spacing_wide
    csp_extreme: float = config.cost_spacing_extreme

    # Dissonance config
    cfg_pt_cost: float = config.passing_tone_cost
    cfg_half_res: float = config.half_resolved_cost
    cfg_unres: float = config.unresolved_dissonance_cost
    cfg_susp: float = config.suspension_reward
    cfg_susp_zone: float = config.suspension_zone_onset
    cfg_susp_chain: float = config.suspension_chain_reward
    cfg_apt: float = config.accented_passing_cost
    cfg_upsd: float = config.unprepared_strong_dissonance
    cfg_mod_mult: float = config.moderate_beat_multiplier
    cfg_tritone: float = config.tritone_surcharge
    cfg_mtp: float = config.melodic_tritone_penalty

    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    # Precompute tritone as a 7x7 bool lookup for O(1) inner-loop check
    _tri_lookup: list[list[bool]] = [[False] * 8 for _ in range(8)]
    for _tp in tritone_set:
        _tpl: list[int] = sorted(_tp)
        _tri_lookup[_tpl[0]][_tpl[1]] = True
        _tri_lookup[_tpl[1]][_tpl[0]] = True

    # Precompute beat strengths as integers for fast comparison
    # 0=weak, 1=moderate, 2=strong
    _BS_MAP: dict[str, int] = {"weak": 0, "moderate": 1, "strong": 2}
    beat_ints: list[int] = [_BS_MAP[g.beat_strength] for g in grid]

    # Beat 0: must be a knot
    assert grid[0].is_knot, "First grid position must be a knot"
    seed_pl: int = grid[0].knot_pl
    assert seed_pl is not None
    seed_state: State = (seed_pl, seed_pl)

    # cost_map[t] maps State -> cumulative cost
    # pred_map[t] maps State -> predecessor State
    cost_map, pred_map = seeded_maps(n=n, seed_state=seed_state)

    if soft_first_window and grid[0].chord_tones:
        first_choices = cap_filter_pls(
            [pl for pl in range(max(pl_low, seed_pl - soft_first_window),
                                min(pl_high, seed_pl + soft_first_window) + 1)
             if ((opening_degree - 1 + pl) % 7) + 1 in grid[0].chord_tones],
            comp_pl_low, comp_pl_high, allowed_pls,
        )
        for pl in first_choices:
            cost_map[0][pl, pl] = abs(pl - seed_pl) * soft_last_pull
            pred_map[0][pl, pl] = None

    n_minus1: int = max(n - 1, 1)

    for t in range(1, n):
        gp: GridPosition = grid[t]
        curr_bi: int = beat_ints[t]
        prev_bi: int = beat_ints[t - 1]
        pp_bi: int = beat_ints[t - 2] if t >= 2 else -1

        # Legal pitch levels at this position
        if gp.is_knot:
            assert gp.knot_pl is not None
            if soft_last and t == n - 1:
                # The final knot may deviate within +/- the soft window
                # (clamped to range), paying the pull toward its anchor below.
                legal_pls: list[int] = cap_filter_pls(
                    [pl for pl in range(
                        gp.knot_pl - soft_last_window, gp.knot_pl + soft_last_window + 1
                    ) if pl_low <= pl <= pl_high],
                    comp_pl_low, comp_pl_high, allowed_pls,
                ) or [gp.knot_pl]
                # A soft knot is a choice, so its window pays the position's forbidden degrees like a free
                # position (`forbidden_degree_cost`, below): priced, never filtered, so the window never empties.
                # The departed-vertical veto below cannot reach the FINAL note
                # (it has no successor transition), so a soft-last window could
                # still slide the interior's cadence arrival onto a bare fourth
                # under the soprano (#0100). When the cadence guard is on and the
                # arrival is a strong beat, keep only the windowed pls consonant
                # against every frozen neighbour (oriented by realised register);
                # fall back to the full window if none clears (D015: realise,
                # checker owns the residue).
                if cadence_strong_consonance and beat_ints[t] == 2 and has_leader:
                    consonant_final: list[int] = []
                    for pl in legal_pls:
                        c_deg: int = ((od_minus1 + pl) % 7) + 1
                        clean: bool = True
                        for j in range(n_nb):
                            nd: int = ((nb_lod1[j] + nb_pls[j][t]) % 7) + 1
                            n_reg: int = nb_pls[j][t] + nb_reg[j]
                            if n_reg == pl:
                                continue
                            if n_reg > pl:
                                up_d, lo_d = nd, c_deg
                            else:
                                up_d, lo_d = c_deg, nd
                            if (
                                _tri_lookup[c_deg][nd]
                                or (up_d - lo_d) % 7 not in CONSONANT_INTERVAL_CLASSES  # lawcheck: L028 both operands are diatonic degrees
                            ):
                                clean = False
                                break
                        if clean:
                            consonant_final.append(pl)
                    if consonant_final:
                        legal_pls = consonant_final
            else:
                legal_pls = [gp.knot_pl]
        else:
            legal_pls = cap_filter_pls(
                range(pl_low, pl_high + 1), comp_pl_low, comp_pl_high, allowed_pls,
            )
            # A HARD chord tone (a caller's chordal support): where the caller marks the position, only the
            # slot's chord degrees are candidates -- the soft strong-beat pull below cannot guarantee one. None
            # everywhere else, so every other solve is byte-identical.
            if hard_chord_tones is not None and hard_chord_tones[t] and gp.chord_tones:
                legal_pls = [pl for pl in legal_pls
                             if ((od_minus1 + pl) % 7) + 1 in gp.chord_tones]  # lawcheck: L028 diatonic position -> 1-based degree, as the cost terms read it

        phrase_frac: float = phrase_start + (phrase_end - phrase_start) * (t / n_minus1)

        target_pl: int = final_pl if final_pl is not None else (
            grid[-1].knot_pl if grid[-1].knot_pl is not None else 0
        )

        contour_t: int = contour_targets[t]
        figure_t: int | None = (
            figure_targets[t] if figure_targets is not None else None
        )
        anti_planing_t: int | None = (
            anti_planing_targets[t] if anti_planing_targets is not None else None
        )
        chord_t: frozenset[int] | None = gp.chord_tones
        lt_deg: int | None = gp.leading_tone_degree
        # W4's beat octave in a single-line solve (`beat_octaves`): this position is a beat whose previous beat is two
        # positions back, so the state's pp holds it. None everywhere but the accompanying walks: byte-identical.
        beat_pair: bool = beat_octaves is not None and beat_octaves[t] and t >= 2
        # Per-neighbour frozen values at this grid position, hoisted out of
        # the state/candidate loops (they do not depend on the solved voice).
        # `lcv`/`lpv` are each neighbour's sounding pl now / at the previous
        # attack; `lpar` its value at the common offset just before this
        # voice's attack (the #0023 parallel-check previous; equals lpv when
        # no neighbour attack falls in the gap). `lcd`/`lpd`/`lpard` are the
        # diatonic degrees of those (pitch-class facts, anchor-independent).
        # `lreg` is the neighbour brought into the solved voice's realised
        # frame (`pl + reg_off`, #0059) for the register costs only.
        lcv: list[int] = [a[t] for a in nb_pls]
        lpv: list[int] = [a[t - 1] for a in nb_pls]
        lpar: list[int] = [a[t] for a in nb_pre]
        lcd: list[int] = [((nb_lod1[j] + lcv[j]) % 7) + 1 for j in range(n_nb)]
        lpd: list[int] = [((nb_lod1[j] + lpv[j]) % 7) + 1 for j in range(n_nb)]
        lpard: list[int] = [((nb_lod1[j] + lpar[j]) % 7) + 1 for j in range(n_nb)]
        lreg: list[int] = [lcv[j] + nb_reg[j] for j in range(n_nb)]
        # `reg_adj` flags the neighbour immediately above and the one immediately below
        # the solved voice HERE (`solver_adjacency.adjacent_neighbours`). The three REGISTER facts read it
        # so they price this voice against the voices it actually stands between; every
        # pitch-class fact below stays folded over all of them. It depends only on the
        # frozen neighbours, so it is computed once per position, not per candidate.
        reg_adj: list[bool] = adjacent_neighbours(lreg, nb_above)

        curr_cost_map: dict[State, float] = {}
        curr_pred_map: dict[State, State | None] = {}
        # Per-column veto census (D003, #0377): how many transitions each hard constraint
        # rejected here, reported only if this column empties (solver_infeasibility). A
        # transition counts against the first veto that fires; counting never feeds a veto,
        # cost or choice, so the solved path is byte-identical.
        n_leap: int = 0
        n_repeat: int = 0
        n_history: int = 0
        n_resolution: int = 0
        n_spacing: int = 0
        n_parallel: int = 0
        n_similar: int = 0
        n_cadence: int = 0

        prev_items: list[tuple[State, float]] = list(cost_map[t - 1].items())

        for prev_state, prev_cost in prev_items:
            pp_val: int = prev_state[0]
            pv: int = prev_state[1]

            pp_pl: int | None = pp_val if t >= 2 else None

            # Precompute prev degree
            prev_deg: int = ((od_minus1 + pv) % 7) + 1

            for cpl in legal_pls:
                diff: int = cpl - pv

                # Early skip: steps beyond octave are almost always pruned
                abs_diff: int = diff if diff >= 0 else -diff
                if abs_diff > 7 and not gp.is_knot:
                    n_leap += 1
                    continue

                # --- Degree computation ---
                curr_deg: int = ((od_minus1 + cpl) % 7) + 1

                # === HARD CONSTRAINTS ===
                chain_reward: float = 0.0
                # HC1 with suspension license (v1.1 item 1; v1.2
                # item 7 adds the pre-cadential zone gate and the
                # chain reward): a repeat is admitted ONLY as a
                # suspension preparation -- into a strong beat that
                # is dissonant against the leader, never twice in a
                # row, and only at phrase positions past the
                # suspension zone onset. The existing dissonance
                # machinery then rewards the prepared dissonance
                # (cfg_susp at the departure evaluation) and the
                # resolution rule below forces the step down. A
                # preparation that IS the previous resolution (prev
                # reached by step down) is a 7-6 chain link.
                # A re-strike the skeleton PINS (`pinned[t]`, #0377) is
                # exempt: at two adjacent hard knots on one pitch level
                # the only candidate here is that level and every state
                # arriving already sounds it, so the veto has nothing to
                # choose between -- it could only refuse the subject's
                # own material. A repeat at a free position or a soft
                # knot is a choice, and still needs the licence.
                common_tone: bool = free_repeats and not (t >= 2 and pp_val == pv)
                if pv == cpl and not pinned[t] and not common_tone:
                    # The held pitch must be dissonant against AT LEAST
                    # ONE neighbour to be a suspension preparation; with a
                    # single neighbour this is exactly the old test.
                    diss_any: bool = False
                    for j in range(n_nb):
                        ld_j: int = lcd[j]
                        if oriented_intervals and nb_above[j]:
                            iv_susp: int = (ld_j - curr_deg) % 7
                        else:
                            iv_susp = (curr_deg - ld_j) % 7
                        if (
                            _tri_lookup[curr_deg][ld_j]
                            or iv_susp not in CONSONANT_INTERVAL_CLASSES
                        ):
                            diss_any = True
                            break
                    licensed: bool = (
                        has_leader
                        and curr_bi == 2
                        and phrase_frac >= cfg_susp_zone
                        and (t < 2 or pp_val != pv)
                        and diss_any
                    )
                    if not licensed:
                        n_repeat += 1
                        continue
                    if t >= 2 and pp_val == pv + 1:
                        chain_reward = cfg_susp_chain
                # Suspension resolution: after a licensed repeat the
                # only legal move is a step down (R015: suspensions
                # resolve downward by step, no exception). A repeat the
                # skeleton PINNED (`pinned[t - 1]`, #0377) was admitted
                # by the pin, not the licence -- it prepares no
                # suspension, so there is nothing to resolve and the
                # move after it is free. Without this a subject pinning
                # three equal notes still refuses, one column later.
                # Under `free_repeats` a repeat is a held common tone, not a suspension: nothing to resolve.
                if t >= 2 and pp_val == pv and cpl != pv - 1 and not pinned[t - 1] and not free_repeats:
                    n_resolution += 1
                    continue
                # A figure loop is a repeated CELL: counted with the repeats (S4.6a).
                if forbid_figure_loops and closes_figure_loop_at(
                        pred_map=pred_map, t=t, state=prev_state, candidate_pl=cpl, grid=grid):
                    n_repeat += 1
                    continue

                if has_leader and pv != cpl:
                    # Hard vetoes folded over every frozen neighbour: a
                    # move forbidden against ANY of them is infeasible. For
                    # a single neighbour this is exactly the old block.
                    f_dir: int = diff
                    vetoed: bool = False
                    for j in range(n_nb):
                        # HC2: spacing ceiling (realised frame, #0059) -- against the
                        # ADJACENT neighbour only. A voice further up the texture does
                        # not bound this one's register; the voice between them does.
                        if reg_adj[j] and abs(cpl - lreg[j]) > cfg_max_spacing:
                            n_spacing += 1
                            vetoed = True
                            break

                        # HC3: parallel perfects. The "previous" neighbour
                        # vertical is taken at the common offset just
                        # before this attack (lpar), so a neighbour move
                        # landing during this voice's sustain is seen
                        # (#0023 realised-parallel leak).
                        l_dir: int = lcv[j] - lpar[j]
                        if f_dir != 0 and l_dir != 0:
                            if oriented_intervals and nb_above[j]:
                                prev_iv: int = (lpard[j] - prev_deg) % 7
                                curr_iv: int = (lcd[j] - curr_deg) % 7
                            else:
                                prev_iv = (prev_deg - lpard[j]) % 7
                                curr_iv = (curr_deg - lcd[j]) % 7
                            if (
                                prev_iv in PERFECT_INTERVAL_CLASSES
                                and curr_iv in PERFECT_INTERVAL_CLASSES
                            ):
                                if prev_iv == curr_iv and (f_dir > 0) == (l_dir > 0):
                                    n_parallel += 1
                                    vetoed = True
                                    break

                            # HC6: similar-motion leaps into perfect consonance
                            if (f_dir > 0) == (l_dir > 0):
                                f_step: int = f_dir if f_dir > 0 else -f_dir
                                l_step: int = l_dir if l_dir > 0 else -l_dir
                                if f_step >= 2 and l_step >= 2:
                                    curr_iv2 = curr_iv
                                    if curr_iv2 in PERFECT_INTERVAL_CLASSES:
                                        n_similar += 1
                                        vetoed = True
                                        break
                    if vetoed:
                        continue

                # HARD: cadence-zone strong-beat dissonance (R015, D012
                # cadence-scoped). The single-voice analogue of the joint
                # solve's veto (solver_pair): a free interior layered against
                # frozen outers only PRICED an unprepared strong-beat
                # dissonance against an upper neighbour, so a cadence-stamp
                # downbeat fourth under the soprano slipped past as a soft
                # cost (#0100). Mirror the joint guarantee here for the
                # cadence/entry interior (cadence_strong_consonance): the
                # DEPARTED vertical (prev) must be consonant against every
                # neighbour, or treated by THIS voice -- a suspension (held
                # from the approach, resolving down by step) or an accented
                # passing tone (step in, step out). The interior is the only
                # mover, so "provably unprepared" is just: its approach is
                # known (t >= 2) and it does not treat the clash. Gated on
                # the cadence zone (phrase_frac_prev) so the veto matches the
                # checker's D012 cadence-bar error scope. Off by default, so
                # every other _find_path caller is byte-identical.
                if (
                    cadence_strong_consonance
                    and prev_bi == 2
                    and t >= 2
                    and pp_pl is not None
                ):
                    phrase_frac_prev: float = (
                        phrase_start
                        + (phrase_end - phrase_start) * ((t - 1) / n_minus1)
                    )
                    if phrase_frac_prev >= cfg_cadence_onset:
                        treated_susp: bool = (
                            pp_pl == pv and cpl == pv - 1
                        )
                        a_step_c: int = pv - pp_pl
                        d_step_c: int = cpl - pv
                        treated_apt: bool = (
                            a_step_c != 0 and d_step_c != 0
                            and (a_step_c if a_step_c > 0 else -a_step_c) == 1
                            and (d_step_c if d_step_c > 0 else -d_step_c) == 1
                            and (a_step_c > 0) == (d_step_c > 0)
                        )
                        if not (treated_susp or treated_apt):
                            cad_vetoed: bool = False
                            for j in range(n_nb):
                                lpd_v: int = lpd[j]
                                if oriented_intervals and nb_above[j]:
                                    up_v: int = lpd_v
                                    lo_v: int = prev_deg
                                else:
                                    up_v = prev_deg
                                    lo_v = lpd_v
                                iv_v: int = (up_v - lo_v) % 7
                                if (
                                    _tri_lookup[prev_deg][lpd_v]
                                    or iv_v not in CONSONANT_INTERVAL_CLASSES
                                ):
                                    cad_vetoed = True
                                    break
                            if cad_vetoed:
                                n_cadence += 1
                                continue

                # === SOFT COSTS ===
                # A degree the caller forbids here (a false relation, a tie off its beat's chord, a doubled
                # joint) is PRICED, never filtered (operator ruling 2026-10-07: each is a checker WARNING kind or a
                # listener's rule): above every other term, so it sounds only where no path avoids it.
                total_c: float = chain_reward + (
                    cfg_forbidden if forbidden_degrees is not None and curr_deg in forbidden_degrees[t] else 0.0)

                # Step cost
                step: int = diff if diff >= 0 else -diff
                if step < step_costs_len:
                    total_c += step_costs_tuple[step]
                else:
                    total_c += config.step_beyond_octave_base + config.step_beyond_octave_per * (step - 7)

                # Leap recovery
                if pp_pl is not None:
                    ps: int = pv - pp_val
                    if ps < 0:
                        ps = -ps
                    if ps >= 2:
                        cs: int = step
                        if cs != 1:
                            total_c += cfg_leap_no_recovery
                        else:
                            pd: int = pv - pp_val
                            cd: int = diff
                            if (pd > 0) == (cd > 0):
                                total_c += cfg_leap_no_recovery

                    # Zigzag
                    sa: int = ps
                    sb: int = step
                    if sa == 1 and sb == 1:
                        da: int = pv - pp_val
                        db: int = diff
                        if da != 0 and db != 0 and (da > 0) != (db > 0):
                            total_c += cfg_zigzag

                    # Pitch return
                    if cpl == pp_val:
                        total_c += cfg_pitch_return

                    # Exposed melodic tritone (#0062/#0063), wire-but-zeroed:
                    # the leap pp->prev is a 4<->7 tritone left by leap (not
                    # resolved by step). Guarded on the hoisted weight so the
                    # hot DP loop pays nothing when the term is disabled
                    # (the default / swept-corpus case).
                    if cfg_mtp != 0.0:
                        pp_deg_mt: int = ((od_minus1 + pp_val) % 7) + 1
                        total_c += melodic_tritone_penalty(
                            prev_prev_pl=pp_val, prev_pl=pv, curr_pl=cpl,
                            prev_prev_degree=pp_deg_mt, prev_degree=prev_deg,
                            mode=mode, config=config,
                        )

                # Run penalty: omitted from inner loop for performance.
                # Run tracking would multiply state space by 3*max_run.
                # The run_penalty function is exposed for unit testing.

                # Chord tone cost (strong beats only)
                if curr_bi == 2 and chord_t is not None and curr_deg not in chord_t:
                    total_c += cfg_nct

                # Leading-tone bonus (#0046/#0047): reward landing on the
                # functioning dominant's leading-tone degree so spell_lines
                # has a tone to raise. A soft pull at any position in the
                # span (not a knot, D010/cf. #0042), inert at weight 0.
                if lt_deg is not None and curr_deg == lt_deg:
                    total_c += cfg_lt_bonus

                # Phrase position cost
                if phrase_frac >= cfg_cadence_onset:
                    d_target: int = cpl - target_pl
                    if d_target < 0:
                        d_target = -d_target
                    if d_target <= 2:
                        total_c += cfg_cadence_bonus * phrase_frac

                # Figure-target cost (v1_4 Phase F): where a diminution
                # figure shapes this position, its path replaces the
                # generic contour pull.
                if anti_planing_t is not None:
                    # #0095: strong pull toward the substituted inverted
                    # target, superseding the figure / contour pull here.
                    d_ap: int = cpl - anti_planing_t
                    if d_ap < 0:
                        d_ap = -d_ap
                    total_c += cfg_anti_planing * d_ap
                elif figure_t is not None:
                    d_fig: int = cpl - figure_t
                    if d_fig < 0:
                        d_fig = -d_fig
                    total_c += cfg_figure_target * d_fig
                else:
                    # Contour cost
                    d_cont: int = cpl - contour_t
                    if d_cont < 0:
                        d_cont = -d_cont
                    total_c += cfg_contour_per_step * d_cont

                # Soft last-knot pull: a deviating final knot pays toward its
                # anchor, so the solver keeps the anchor exact unless a clean
                # close needs a step away (inert when soft_last is off).
                if soft_last and t == n - 1 and cpl != soft_last_anchor:
                    d_anchor: int = cpl - soft_last_anchor
                    if d_anchor < 0:
                        d_anchor = -d_anchor
                    total_c += soft_last_pull * d_anchor

                # === PAIRWISE COSTS (only with leader) ===
                # Folded over every frozen neighbour: each contributes its
                # pitch-class terms, summed in tuple order. For a single
                # neighbour (the two-voice case) the loop runs once and every
                # term is added in the same order as the old block, so the
                # result is byte-identical. Register costs (spacing, crossing)
                # read the neighbour in the realised frame (lreg, #0059) and
                # only where it is ADJACENT (reg_adj); pitch-class costs
                # (motion, direct-perfect, dissonance, interval-quality) are
                # anchor-independent and are charged by every neighbour.
                if has_leader:
                    f_dir2: int = diff
                    for j in range(n_nb):
                        lc_j2: int = lcv[j]
                        lp_j2: int = lpv[j]
                        lcd_j: int = lcd[j]
                        lpd_j: int = lpd[j]
                        lreg_j: int = lreg[j]
                        above_j: bool = nb_above[j]
                        l_dir2: int = lc_j2 - lp_j2

                        # Motion cost
                        if f_dir2 * l_dir2 < 0:
                            total_c += cfg_contrary
                        elif f_dir2 == 0 or l_dir2 == 0:
                            total_c += cfg_oblique
                        else:
                            total_c += cfg_similar

                        # Direct perfect cost
                        if f_dir2 != 0 and l_dir2 != 0 and f_dir2 * l_dir2 > 0:
                            if oriented_intervals and above_j:
                                arr_iv: int = (lcd_j - curr_deg) % 7
                            else:
                                arr_iv = (curr_deg - lcd_j) % 7
                            if arr_iv in PERFECT_INTERVAL_CLASSES:
                                total_c += cfg_direct_perfect

                        # Dissonance at departure (evaluate prev note)
                        if oriented_intervals and above_j:
                            iv_prev: int = (lpd_j - prev_deg) % 7
                        else:
                            iv_prev = (prev_deg - lpd_j) % 7
                        is_tri: bool = _tri_lookup[prev_deg][lpd_j]
                        tri_cost: float = cfg_tritone if is_tri else 0.0

                        if is_tri or iv_prev not in CONSONANT_INTERVAL_CLASSES:
                            if prev_bi == 2:  # strong
                                if pp_pl is not None and pp_pl == pv and cpl == pv - 1:
                                    total_c += cfg_susp + tri_cost
                                elif pp_pl is not None:
                                    a_s: int = pv - pp_pl
                                    d_s: int = cpl - pv
                                    if a_s < 0:
                                        a_s = -a_s
                                    d_s_abs: int = d_s if d_s >= 0 else -d_s
                                    if (
                                        a_s == 1 and d_s_abs == 1
                                        and (pv - pp_pl) != 0 and d_s != 0
                                        and ((pv - pp_pl) > 0) == (d_s > 0)
                                    ):
                                        total_c += cfg_apt + tri_cost
                                    else:
                                        total_c += cfg_upsd + tri_cost
                                else:
                                    total_c += cfg_upsd + tri_cost
                            else:
                                a_by_step: bool = pp_pl is not None and abs(pv - pp_pl) == 1
                                d_by_step: bool = abs(cpl - pv) == 1
                                if a_by_step and d_by_step:
                                    wc: float = cfg_pt_cost
                                elif a_by_step or d_by_step:
                                    wc = cfg_half_res
                                else:
                                    wc = cfg_unres
                                if prev_bi == 1:  # moderate
                                    wc *= cfg_mod_mult
                                total_c += wc + tri_cost

                        # Spacing cost (realised frame) -- ADJACENT neighbour only,
                        # so the width this voice is priced on is the one a listener
                        # hears it against, not the sum of every gap above it.
                        if reg_adj[j]:
                            total_c += _spacing_cost(
                                abs(cpl - lreg_j), sp_crit, sp_tight, sp_il, sp_ih, sp_wide,
                                csp_crit, csp_tight, csp_wide, csp_extreme,
                            )

                        # Interval quality (strong beats)
                        if curr_bi == 2:
                            if oriented_intervals and above_j:
                                iv_q: int = (lcd_j - curr_deg) % 7
                            else:
                                iv_q = (curr_deg - lcd_j) % 7
                            if iv_q in PERFECT_INTERVAL_CLASSES:
                                total_c += cfg_perfect_strong

                        # Voice crossing (realised frame) -- ADJACENT neighbour only.
                        # Passing the voice next to this one is the crossing; once past
                        # it, being past the voices beyond it is the same event, not a
                        # second one.
                        if reg_adj[j] and above_j and cpl > lreg_j:
                            depth: int = cpl - lreg_j
                            total_c += cfg_vc_base + cfg_vc_per * depth
                        elif reg_adj[j] and not above_j and cpl < lreg_j:
                            depth = lreg_j - cpl
                            total_c += cfg_vc_base + cfg_vc_per * depth

                        # Beat octave (W4, `beat_octaves`): an octave/unison with this neighbour on this beat AND on
                        # the previous one (two positions back, the state's pp), either voice having moved between.
                        if beat_pair and (curr_deg - lcd_j) % 7 == 0:  # lawcheck: L028 a degree identity
                            nb_pp: int = nb_pls[j][t - 2]
                            if ((od_minus1 + pp_val - nb_lod1[j] - nb_pp) % 7 == 0  # lawcheck: L028 a degree identity
                                    and (cpl != pp_val or lc_j2 != nb_pp)):
                                total_c += cfg_beat_octave

                cum: float = prev_cost + total_c
                new_state: State = (pv, cpl)

                if new_state not in curr_cost_map or cum < curr_cost_map[new_state]:
                    if history_gate is not None and not history_gate(
                            recent_pitch_levels(pred_map=pred_map, t=t, state=prev_state, depth=t) + [cpl]):
                        n_history += 1
                        continue
                    curr_cost_map[new_state] = cum
                    curr_pred_map[new_state] = prev_state

        # Beam prune
        if len(curr_cost_map) > cfg_beam_width:
            sorted_states: list[tuple[State, float]] = sorted(
                curr_cost_map.items(), key=lambda x: x[1]
            )
            pruned_cost: dict[State, float] = {}
            pruned_pred: dict[State, State | None] = {}
            for i in range(cfg_beam_width):
                s, c = sorted_states[i]
                pruned_cost[s] = c
                pruned_pred[s] = curr_pred_map[s]
            curr_cost_map = pruned_cost
            curr_pred_map = pruned_pred

        cost_map[t] = curr_cost_map
        pred_map[t] = curr_pred_map

        if not curr_cost_map:
            if infeasible_out is not None:
                infeasible_out.append(solve_death(
                    onset=gp.onset, beat=gp.beat_strength, states=len(prev_items),
                    voices=(VoiceAtDeath(
                        attacks=True, candidates=tuple(legal_pls),
                        sounding=sounding(cost_map[t - 1], 1),
                    ),),
                    leap_beyond_octave=n_leap, repeat=n_repeat,
                    suspension_resolution=n_resolution, spacing=n_spacing,
                    parallel_perfect=n_parallel, similar_leap_to_perfect=n_similar,
                    cadence_dissonance=n_cadence, history_gate=n_history,
                ))
            return None

    # Termination: find lowest-cost state at final beat. A soft last knot has
    # no fixed target (its anchor only pulls), so any windowed final pl wins on
    # cost -- do not pin the termination to the anchor.
    final_target: int | None = final_pl
    if final_target is None and grid[-1].is_knot and not soft_last:
        final_target = grid[-1].knot_pl

    best_state: State | None = None
    best_cost: float = INF

    for state, c in cost_map[n - 1].items():
        if final_target is not None and state[1] != final_target:
            continue
        if c < best_cost:
            best_cost = c
            best_state = state

    # If no state matches the final target, take the best regardless
    if best_state is None:
        for state, c in cost_map[n - 1].items():
            if c < best_cost:
                best_cost = c
                best_state = state

    if best_state is None:
        return None

    # Backtrack
    path_states: list[State] = [best_state]
    for t in range(n - 1, 0, -1):
        pred: State | None = pred_map[t].get(path_states[-1])
        assert pred is not None, f"Backtrack failed at position {t}"
        path_states.append(pred)
    path_states.reverse()

    pitch_levels: list[int] = []
    degrees: list[int] = []
    breakdowns: list[dict[str, float]] = [{}] * n

    for st in path_states:
        pl: int = st[1]
        pitch_levels.append(pl)
        degrees.append(((od_minus1 + pl) % 7) + 1)

    return SolverResult(
        degrees=tuple(degrees),
        pitch_levels=tuple(pitch_levels),
        total_cost=best_cost,
        cost_breakdown=tuple(breakdowns),
    )


# ---------------------------------------------------------------------------
# Public API (section 6)
# ---------------------------------------------------------------------------

def solve_episode_voice(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    existing_voice: ExistingVoiceGrid | None,
    pl_low: int,
    pl_high: int,
    opening_degree: int,
    metre: tuple[int, int],
    mode: str,
    chord_tones_per_beat: list[frozenset[int]] | None = None,
    leading_tone_per_beat: list[int | None] | None = None,
    figure_targets: list[int | None] | None = None,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    final_pl: int | None = None,
    contour_apex: int = 4,
    contour_apex_pos: float = 0.65,
    config: SolverConfig | None = None,
    frozen_neighbours: tuple[FrozenNeighbour, ...] | None = None,
    soft_first_window: int = 0,
    soft_last_window: int = 0,
    soft_last_pull: float = 0.0,
    oriented_intervals: bool = False,
    cadence_strong_consonance: bool = False,
    anti_planing_targets: list[int | None] | None = None,
    comp_pl_low: int | None = None,
    comp_pl_high: int | None = None,
    allowed_pls: frozenset[int] | None = None,
    infeasible_out: list[SolveDeath] | None = None,
    forbid_figure_loops: bool = False,
    history_gate: Callable[[list[int]], bool] | None = None,
    hard_chord_tones: list[bool] | None = None,
    free_repeats: bool = False,
    forbidden_degrees: list[frozenset[int]] | None = None,
    beat_octaves: list[bool] | None = None,
) -> SolverResult | None:
    """Find the optimal diatonic path through the rhythm grid.

    Returns None if hard constraints block all transitions -- the caller
    should retry with a lighter transform. A caller that passes
    `infeasible_out` receives, on None, one `SolveDeath` for the column where
    the search emptied: its candidates, what the surviving states sounded, and
    how many transitions each hard constraint vetoed there (D003, #0377).

    `comp_pl_low/comp_pl_high/allowed_pls` are the voice's capability bound
    (#0111 Stage 2.1) in this solve's pl-frame: the path is enumerated only
    within the instrument compass (and, for a natural brass, its harmonic-series
    pl set), so an out-of-compass figure is never produced (D010 prevent).
    comp_pl_low None = no capability threaded (a direct fixture) -> inert.

    `hard_chord_tones` (one flag per grid position) restricts each marked non-knot position to the degrees of its
    `chord_tones_per_beat` entry: a HARD chord tone, where the default prices a non-chord tone on a strong beat
    only. An accompanying walk (`accompany.accompany_grids.walk_grid`, the partite's) marks every beat and each
    harmony change (docs/Tier3_Design/trio_continuo.md S3); None (every other caller) is byte-identical.

    `free_repeats` admits a repeated pitch ONCE as a COMMON TONE -- no suspension licence, no forced step down after
    it, but never a third strike of one pitch (HC1 is the anti-stasis rule of a melodic line; a chordal support keeps
    its common tones, and Bob refused a support striking one pitch a whole bar). Only the trio continuo's support set
    it, and its stage was deleted 2026-10-07: no caller sets it now (kept by the operator's deletion brief); False,
    byte-identical.

    `forbidden_degrees` (one set per grid position) PRICES those degrees at each position (`forbidden_degree_cost`,
    above every other term), never filters them (operator ruling 2026-10-07): an accompanying line's caller forbids,
    where a line over it sounds a degree in another form (an F# against the walk's F), the false relation it would
    strike (Bob 2026-10-03), and the partite walk a tie off its beat's chord or a doubled joint. A path sounds one
    only where none avoids it, and the solve never refuses for it. None everywhere else, byte-identical. A hard knot
    is the skeleton's: its single candidate pays the same on every path, so it chooses nothing.

    `beat_octaves` (one flag per grid position) marks a beat whose previous beat lies two positions back (an 8th grid
    in a quarter beat): there an octave/unison against a frozen neighbour that the previous beat also sounded, with
    either voice moved between them, pays `beat_octave_cost` -- the W4 fact the joint pair solve prices
    (`solver_costs_beat`), which consecutive-position parallels cannot see across a passing 8th. An accompanying walk
    in 8ths sets it (`accompany_line`; Bob 2026-10-03: the bass recorder doubling the viol in octaves on the beat);
    None everywhere else, byte-identical.

    The hard constraints always apply: the former `hard_constraints=False`
    leader-aware organum fallback mode is deleted (L030, no degrade-and-continue).
    A voice that cannot be solved under the hard constraints returns None and the
    caller rejects the rep at source, never solving with the blocks turned off.

    `frozen_neighbours` (three_voice_texture.md T1b sub-step 2) solves this
    voice against an ordered tuple of frozen neighbours -- the middle voice of
    a three-voice texture against its frozen outer pair, or the accompanied
    canon's free bass under both canonic voices. Every PITCH-CLASS cost folds
    over all of them; the three REGISTER facts (the spacing cost, the HC2
    spacing ceiling, the voice-crossing cost) are measured against the
    ADJACENT neighbour on each side, chosen per grid position by
    `solver_adjacency.adjacent_neighbours`. It is mutually exclusive with `existing_voice`
    (the two-voice convenience), which lifts to a single reg_off==0 neighbour
    -- trivially adjacent, so that path is byte-identical either way.

    `cadence_strong_consonance` (#0100) HARD-vetoes an unprepared strong-beat
    dissonance against any frozen neighbour inside the cadence zone, the
    single-voice analogue of the joint solve's R015 veto. The excised
    interior-voice layering (`layer_interior_voice`, gone 2026-06-28) was what
    set it True -- so a stamp downbeat could not land a bare fourth under the
    frozen soprano; no current caller sets it, so the flag is DORMANT (it
    re-arms with the N-voice cadence/interior work, nvoice_readiness.md R4.5),
    and every caller leaves it off -- byte-identical.
    """
    # Assertions (section 8)
    assert len(rhythm_grid) >= 2, f"rhythm_grid must have >= 2 positions, got {len(rhythm_grid)}"
    assert len(knots) >= 2, f"knots must have >= 2 entries, got {len(knots)}"

    # Knots strictly increasing
    for i in range(1, len(knots)):
        assert knots[i].onset > knots[i - 1].onset, (
            f"Knot onsets not strictly increasing: {knots[i - 1].onset} >= {knots[i].onset}"
        )

    # Knot onsets must correspond to grid onsets
    grid_onsets: set[Fraction] = {onset for onset, _ in rhythm_grid}
    for k in knots:
        assert k.onset in grid_onsets, (
            f"Knot onset {k.onset} not in rhythm_grid onsets"
        )

    # First/last alignment
    assert knots[0].onset == rhythm_grid[0][0], (
        f"First knot onset {knots[0].onset} != first grid onset {rhythm_grid[0][0]}"
    )
    assert knots[-1].onset == rhythm_grid[-1][0], (
        f"Last knot onset {knots[-1].onset} != last grid onset {rhythm_grid[-1][0]}"
    )

    # Build the frozen multi-voice context. An explicit `frozen_neighbours`
    # (the three-voice middle solved against its outer pair) takes precedence;
    # otherwise a single `existing_voice` lifts to a one-element reg_off==0
    # context (byte-identical to the old single-neighbour path); a bare solo is
    # the empty tuple.
    assert not (existing_voice is not None and frozen_neighbours is not None), (
        "Pass existing_voice OR frozen_neighbours, never both"
    )
    if frozen_neighbours is not None:
        neighbours: tuple[FrozenNeighbour, ...] = frozen_neighbours
    elif existing_voice is not None:
        neighbours = (_neighbour_from_existing(existing_voice),)
    else:
        neighbours = ()

    # Every neighbour's per-position arrays must align with the grid.
    for nb in neighbours:
        assert len(nb.degrees) == len(rhythm_grid), (
            f"neighbour has {len(nb.degrees)} degree entries, "
            f"grid has {len(rhythm_grid)}"
        )
        assert len(nb.pitch_levels) == len(rhythm_grid), (
            f"neighbour has {len(nb.pitch_levels)} pitch_level entries, "
            f"grid has {len(rhythm_grid)}"
        )
        assert (
            nb.pre_pitch_levels is None
            or len(nb.pre_pitch_levels) == len(rhythm_grid)
        ), (
            f"neighbour pre_pitch_levels has {len(nb.pre_pitch_levels or ())} "
            f"entries, grid has {len(rhythm_grid)}"
        )

    # Chord tones length
    if chord_tones_per_beat is not None:
        assert len(chord_tones_per_beat) == len(rhythm_grid), (
            f"chord_tones_per_beat has {len(chord_tones_per_beat)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Leading-tone targets length (#0046/#0047)
    if leading_tone_per_beat is not None:
        assert len(leading_tone_per_beat) == len(rhythm_grid), (
            f"leading_tone_per_beat has {len(leading_tone_per_beat)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Figure targets length (v1_4 Phase F)
    assert hard_chord_tones is None or (len(hard_chord_tones) == len(rhythm_grid) and chord_tones_per_beat is not None), (
        f"hard_chord_tones marks {None if hard_chord_tones is None else len(hard_chord_tones)} positions of a "
        f"{len(rhythm_grid)}-onset grid; it marks every position and needs chord_tones_per_beat to read the chord from")
    assert forbidden_degrees is None or len(forbidden_degrees) == len(rhythm_grid), (
        f"forbidden_degrees marks {len(forbidden_degrees or [])} positions of a {len(rhythm_grid)}-onset grid")
    assert beat_octaves is None or len(beat_octaves) == len(rhythm_grid), (
        f"beat_octaves marks {len(beat_octaves or [])} positions of a {len(rhythm_grid)}-onset grid")
    if figure_targets is not None:
        assert len(figure_targets) == len(rhythm_grid), (
            f"figure_targets has {len(figure_targets)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Anti-planing targets length (#0095)
    if anti_planing_targets is not None:
        assert len(anti_planing_targets) == len(rhythm_grid), (
            f"anti_planing_targets has {len(anti_planing_targets)} entries, "
            f"grid has {len(rhythm_grid)}"
        )

    # Opening position reachable
    assert pl_low <= 0 <= pl_high, (
        f"Opening position (pl=0) not in range [{pl_low}, {pl_high}]"
    )

    # Widen range to include all knot PLs -- the skeleton is authoritative. The
    # band stays WIDE (it covers the hard-knot singletons the DP must place); the
    # capability compass bound is applied to the FREE enumeration inside
    # `_find_path` (#0111 Stage 2.1, cap_filter_pls), not by narrowing this band.
    for k in knots:
        pl_low = min(pl_low, k.pitch_level)
        pl_high = max(pl_high, k.pitch_level)

    # Load config
    cfg: SolverConfig = config if config is not None else load_solver_config()

    # Build grid
    grid: list[GridPosition] = _build_grid(
        rhythm_grid=rhythm_grid,
        knots=knots,
        metre=metre,
        chord_tones_per_beat=chord_tones_per_beat,
        leading_tone_per_beat=leading_tone_per_beat,
    )

    # Contour targets
    contour_targets: list[int] = _compute_contour_targets(
        grid=grid,
        pl_low=pl_low,
        pl_high=pl_high,
        contour_apex=contour_apex,
        contour_apex_pos=contour_apex_pos,
    )

    result: SolverResult | None = _find_path(
        grid=grid,
        neighbours=neighbours,
        pl_low=pl_low,
        pl_high=pl_high,
        opening_degree=opening_degree,
        mode=mode,
        contour_targets=contour_targets,
        figure_targets=figure_targets,
        phrase_start=phrase_position_start,
        phrase_end=phrase_position_end,
        final_pl=final_pl,
        config=cfg,
        soft_first_window=soft_first_window,
        soft_last_window=soft_last_window,
        soft_last_pull=soft_last_pull,
        oriented_intervals=oriented_intervals,
        cadence_strong_consonance=cadence_strong_consonance,
        anti_planing_targets=anti_planing_targets,
        comp_pl_low=comp_pl_low,
        comp_pl_high=comp_pl_high,
        allowed_pls=allowed_pls,
        infeasible_out=infeasible_out,
        forbid_figure_loops=forbid_figure_loops, history_gate=history_gate,
        hard_chord_tones=hard_chord_tones,
        free_repeats=free_repeats,
        forbidden_degrees=forbidden_degrees,
        beat_octaves=beat_octaves,
    )

    return result
