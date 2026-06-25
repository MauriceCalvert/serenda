"""Interior-voice layering and follower preparation for the episode renderer.

Covers the follower-knot preparation and organum fallback (#0017/#0069), the
reactive middle-voice layer (approach B) and the joint-3 co-equal solve
(approach A, #0081), and the shared free-line-vs-frozen interior solve the
cadence / development-entry renderers reuse (`layer_interior_voice`).
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import (
    EPISODE_SOFT_KNOT_PULL,
    EPISODE_SOFT_KNOT_WINDOW,
    MIDDLE_VOICE_ANCHOR_DEGREE,
)
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Instrument,
    Note,
    Scoring,
)
from episode.episode_solver import (
    EpisodeKnot,
    ExistingVoiceGrid,
    FrozenNeighbour,
    PairVoiceInput,
    SolverResult,
    solve_episode_joint,
    solve_episode_voice,
)
from episode.render_grids import (
    _pl_range_and_octave,
    _resample_pre_attack_pls,
    _resample_to_grid,
)
from episode.render_knots import (
    _build_knots,
    _decouple_locked_knots,
    _octave_shift_if_needed,
)
from episode.render_solve import (
    _FULL_OCTAVE_KNOT_WINDOW,
    _solve_with_window_escalation,
)
from episode.render_types import InteriorOuter, StartSeam
from episode.rhythm_transform import TransformedGrid
from episode.solver_constraints import _vertical_dissonant
from episode.solver_types import PERFECT_INTERVAL_CLASSES
from planner.harmonic_planner import (
    chord_degrees_in_frame,
    slot_at,
    spell_lines,
)
from tracer import get_tracer
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    compute_diatonic_bounds,
    diatonic_pos_to_midi,
    parse_key,
)


def _prepare_follower(
    lower_deg_t: tuple[int, ...],
    lower_pls_t: tuple[int, ...],
    f_grid: TransformedGrid,
    leader_result: SolverResult,
    leader_grid: TransformedGrid,
    pl_low: int,
    pl_high: int,
    lower_opening: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
) -> tuple[list[EpisodeKnot], tuple[int, ...], tuple[int, ...]]:
    """Follower knots plus the resampled leader for one repetition:
    build knots from the sliced skeleton, register-shift them, then
    decouple contour-locked knots (#0017), excluding first-knot
    candidates that complete a seam parallel when a start_seam is
    given (#0008). Shared by the main follower path and both
    soft-fallback paths — the lock pathology is the same in all three
    (M005)."""
    f_knots: list[EpisodeKnot] = _build_knots(
        degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
    )
    _, f_knots = _octave_shift_if_needed(
        pitch_levels=lower_pls_t, knots=f_knots,
        pl_low=pl_low, pl_high=pl_high,
    )
    resampled_degs, resampled_pls = _resample_to_grid(
        result=leader_result,
        source_grid=list(leader_grid.positions),
        target_grid=list(f_grid.positions),
    )
    f_knots = _decouple_locked_knots(
        f_knots=f_knots, f_grid=f_grid, leader_pls=resampled_pls,
        leader_degrees=resampled_degs,
        lower_opening=lower_opening, pl_low=pl_low, pl_high=pl_high,
        follower_is_above=follower_is_above,
        harmonic_grid=harmonic_grid, frame_key=key, metre=metre,
        rep_onset=rep_onset, bar_length=bar_length,
        start_seam=start_seam,
    )
    return f_knots, resampled_degs, resampled_pls


def _organum_follower(
    f_grid: TransformedGrid,
    f_knots: list[EpisodeKnot],
    resampled_degs: tuple[int, ...],
    resampled_pls: tuple[int, ...],
    leader_opening: int,
    leader_is_above: bool,
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    f_chord: list[frozenset[int]] | None,
    f_fig: list[int | None],
    metre: tuple[int, int],
    mode: str,
    phrase_start: float,
    phrase_end: float,
) -> SolverResult | None:
    """#0069 guaranteed-feasible fallback for an episode-infeasible subject.

    When no transform pair admits a clean JOINT solve against the pinned
    leader -- the D013/R015 hard blocks stay infeasible even at a
    full-octave follower window -- solve the follower SOLO with the leader
    as a soft-cost-only existing voice (hard_constraints=False, the v1.3
    leader-aware organum mode). Pairwise perfect/dissonance blocks then
    cannot fail the solve, so a realisation always exists; any residual
    parallel is left for the checker to flag rather than aborting the whole
    compose (D015: log + continue, never abort on a feasibility fault; D008:
    handled in the layer that owns episode realisation). Deterministic
    (A005): same inputs, same path. The follower's knots stay hard anchors,
    so the opening/seam contracts the caller already wrote into f_knots are
    honoured."""
    return solve_episode_voice(
        rhythm_grid=list(f_grid.positions),
        knots=f_knots,
        existing_voice=ExistingVoiceGrid(
            degrees=resampled_degs,
            pitch_levels=resampled_pls,
            opening_degree=leader_opening,
            is_above=leader_is_above,
        ),
        pl_low=pl_low, pl_high=pl_high,
        opening_degree=lower_opening,
        metre=metre, mode=mode,
        chord_tones_per_beat=f_chord,
        figure_targets=f_fig,
        phrase_position_start=phrase_start,
        phrase_position_end=phrase_end,
        hard_constraints=False,
    )


def _build_middle_grid(
    middle_voice: int,
    leader_grid: TransformedGrid,
    follower_grid: TransformedGrid,
    spec: EpisodeSpec,
    key: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[
    int, int, int, int, int,
    list[tuple[Fraction, Fraction]], list[EpisodeKnot], list[frozenset[int]],
]:
    """The interior voice's register frame, merged grid and anchor knots —
    shared by the reactive layering (`_layer_middle_voice`, approach B) and the
    joint-3 solve (`_solve_three_voice_joint`, approach A).

    The middle carries no skeleton (D005): it rides the MERGED grid of the two
    outer voices (the sorted union of their attack onsets, so every realised
    outer vertical lands on a middle position) and opens/closes on its register
    anchor (pl 0), the interior free. The pl bounds AND the octave they are
    framed in come from one source (`_pl_range_and_octave`) so realisation and
    the bounds share a frame. Returns
    (open_deg, open_oct, base_pos, pl_low, pl_high, grid_positions, knots,
    chord_tones)."""
    open_deg: int = MIDDLE_VOICE_ANCHOR_DEGREE
    mid_inst: Instrument = scoring.assignments[middle_voice]
    pl_low, pl_high, open_oct = _pl_range_and_octave(
        spec=spec, voice=middle_voice, opening_degree=open_deg, key=key,
        instrument_range=(mid_inst.sounding_low, mid_inst.sounding_high),
    )
    mid_base_pos: int = open_oct * 7 + (open_deg - 1)

    l_pos: tuple[tuple[Fraction, Fraction], ...] = leader_grid.positions
    f_pos: tuple[tuple[Fraction, Fraction], ...] = follower_grid.positions
    span_end: Fraction = max(
        l_pos[-1][0] + l_pos[-1][1], f_pos[-1][0] + f_pos[-1][1]
    )
    onsets: list[Fraction] = sorted({o for o, _d in l_pos} | {o for o, _d in f_pos})
    grid_positions: list[tuple[Fraction, Fraction]] = [
        (o, (onsets[i + 1] if i + 1 < len(onsets) else span_end) - o)
        for i, o in enumerate(onsets)
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=grid_positions[0][0], degree=open_deg, pitch_level=0),
        EpisodeKnot(onset=grid_positions[-1][0], degree=open_deg, pitch_level=0),
    ]
    mid_chord: list[frozenset[int]] = [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=onset), frame_key=key,
        )
        for onset, _dur in grid_positions
    ]
    return (
        open_deg, open_oct, mid_base_pos, pl_low, pl_high,
        grid_positions, knots, mid_chord,
    )


def _frozen_outer_neighbour(
    result: SolverResult,
    source_grid: tuple[tuple[Fraction, Fraction], ...],
    target_grid: list[tuple[Fraction, Fraction]],
    opening_degree: int,
    base_pos: int,
    middle_base_pos: int,
    is_above: bool,
) -> FrozenNeighbour:
    """Lift one solved outer voice to a FrozenNeighbour in the middle voice's
    realised frame: resample it onto the middle's grid (sustain-aware, plus the
    #0023 pre-attack samples for the parallel check) and set reg_off so its
    pitch levels are compared in the middle's anchor frame (#0059)."""
    degs, pls = _resample_to_grid(
        result=result, source_grid=list(source_grid), target_grid=target_grid,
    )
    pre: tuple[int, ...] = _resample_pre_attack_pls(
        result=result, source_grid=list(source_grid), target_grid=target_grid,
    )
    return FrozenNeighbour(
        degrees=degs, pitch_levels=pls, opening_degree=opening_degree,
        is_above=is_above, pre_pitch_levels=pre,
        reg_off=base_pos - middle_base_pos,
    )


def _layer_middle_voice(
    middle_voice: int,
    top_voice: int,
    leader_voice: int,
    leader_result: SolverResult,
    leader_grid: TransformedGrid,
    leader_base_pos: int,
    leader_opening_degree: int,
    follower_voice: int,
    follower_result: SolverResult,
    follower_grid: TransformedGrid,
    follower_base_pos: int,
    follower_opening_degree: int,
    spec: EpisodeSpec,
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    phrase_start: float,
    phrase_end: float,
) -> tuple[SolverResult, list[tuple[Fraction, Fraction]], int, int]:
    """Layer the interior voice as a free line against the frozen outer pair
    (three_voice_texture.md T1b sub-step 3). The two outer voices are already
    solved; freeze them and solve the middle against BOTH with the generalized
    multi-voice solver (every pairwise constraint folds over both neighbours).

    The middle carries no skeleton (D005: it is computed, not predefined). It
    rides the MERGED grid of the two outer voices — the sorted union of their
    attack onsets — so every realised vertical with either outer voice lands on
    one of its grid positions. Solving on the per-voice follower grid alone
    leaves the #0023 realised-parallel leak: a leader move during a follower
    sustain is a common offset the middle's grid never sampled, so the fold
    cannot see it. On the merged grid that offset is a middle attack and the
    hard parallel veto fires (the same reason solve_episode_pair merges).

    The middle opens and closes on its register anchor (pl 0), the interior
    free. It ALWAYS sounds: the clean hard-constrained solve is preferred, and
    where the pinned endpoints admit none, the guaranteed-feasible relaxation
    (hard_constraints=False — soft costs still steer away from clashes, no hard
    veto can fail) realises it deterministically, residual verticals left to
    the checker (D015: log + continue, never abort; the same sanctioned
    realisation the outer pair uses for an episode-infeasible subject)."""
    (open_deg, open_oct, mid_base_pos, pl_low, pl_high,
     grid_positions, knots, mid_chord) = _build_middle_grid(
        middle_voice=middle_voice, leader_grid=leader_grid,
        follower_grid=follower_grid, spec=spec, key=key,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    l_pos: tuple[tuple[Fraction, Fraction], ...] = leader_grid.positions
    f_pos: tuple[tuple[Fraction, Fraction], ...] = follower_grid.positions

    nb_leader: FrozenNeighbour = _frozen_outer_neighbour(
        result=leader_result, source_grid=l_pos,
        target_grid=grid_positions, opening_degree=leader_opening_degree,
        base_pos=leader_base_pos, middle_base_pos=mid_base_pos,
        is_above=(leader_voice == top_voice),
    )
    nb_follower: FrozenNeighbour = _frozen_outer_neighbour(
        result=follower_result, source_grid=f_pos,
        target_grid=grid_positions, opening_degree=follower_opening_degree,
        base_pos=follower_base_pos, middle_base_pos=mid_base_pos,
        is_above=(follower_voice == top_voice),
    )

    # The middle's opening is the hard continuity seed; its CLOSE is a soft
    # anchor (no structural final pitch — it is a free line, D005). Widen the
    # soft window (2 -> 4 -> 7) under hard constraints until a clean line
    # exists, exactly as the outer pair escalates its follower knot window: a
    # wide-enough close always clears a pinned conflict, so the hard solve —
    # which alone forbids the realised parallels — succeeds rather than relaxing
    # into one. Only if a full-octave soft close still fails (a genuinely
    # over-determined frame) does the guaranteed-feasible relaxation realise the
    # line, residual verticals left to the checker (D015: log + continue).
    def _solve_middle(window: int) -> SolverResult | None:
        return solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=(nb_leader, nb_follower),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            soft_last_window=window, soft_last_pull=EPISODE_SOFT_KNOT_PULL,
            oriented_intervals=True,
        )

    escalated: tuple[SolverResult, int] | None = (
        _solve_with_window_escalation(solve=_solve_middle)
    )
    if escalated is not None:
        return (escalated[0], grid_positions, open_deg, open_oct)
    result: SolverResult | None = solve_episode_voice(
        rhythm_grid=grid_positions, knots=knots, existing_voice=None,
        frozen_neighbours=(nb_leader, nb_follower),
        pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
        metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
        phrase_position_start=phrase_start, phrase_position_end=phrase_end,
        hard_constraints=False, soft_last_window=_FULL_OCTAVE_KNOT_WINDOW,
        soft_last_pull=EPISODE_SOFT_KNOT_PULL, oriented_intervals=True,
    )
    assert result is not None, (
        f"Middle voice {middle_voice} layering found no line even with hard "
        f"constraints relaxed — the guaranteed-feasible solve cannot fail "
        f"(grid of {len(grid_positions)} positions)"
    )
    return (result, grid_positions, open_deg, open_oct)


def _joint_functions_and_tessitura(
    *,
    func_row: tuple[str, ...] | None,
    by_voice: dict[int, PairVoiceInput],
    ordered_voices: list[int],
) -> tuple[list[str] | None, list[int | None] | None]:
    """Resolve the scheduled function row + F5 tessitura targets into the joint
    solve's voice order (base_pos descending). Returns (None, None) -- the
    byte-identical unscheduled path -- when there is no row, or when the joint's
    voices are not the schedule's full voice set (a >3-voice consort solves a
    subset here; wiring a partial row would mis-place the foundation/lead, so it
    is deferred -- F4b scope is the 3-voice consort).

    The tessitura derivation keys the inner-gap on the realised REGISTER rank,
    not the static slot, so it TOLERATES a consort that crosses voices
    (FD-12/#0103) -- exactly what stopped the live sinfonia crashing. The only
    gates are this partial-voice-set early return plus the derivation's own
    coverage (every voice banded) and band-validity (lo <= hi) asserts. The
    `functions` list is built in the joint's base_pos order from the slot-keyed
    row, so the foundation / lead land on whichever voices hold those slots."""
    if func_row is None:
        return None, None
    voice_count: int = len(func_row)
    if set(by_voice) != set(range(voice_count)):
        return None, None
    from common.domain import FunctionSchedule
    from planner.function_schedule import (
        derive_tessitura_targets,
        tessitura_bands_from_anchors,
    )
    bands: dict[int, tuple[int, int]] = tessitura_bands_from_anchors(
        base_pos={v: by_voice[v].base_pos for v in by_voice},
        pl_range={v: (by_voice[v].pl_low, by_voice[v].pl_high) for v in by_voice},
    )
    targets: dict[tuple[int, int], int] = derive_tessitura_targets(
        schedule=FunctionSchedule(table=(func_row,)), bands=bands,
    )
    functions: list[str] = [func_row[v] for v in ordered_voices]
    tessitura: list[int | None] = [targets[(v, 0)] for v in ordered_voices]
    return functions, tessitura


def _solve_three_voice_joint(
    leader_input: PairVoiceInput,
    follower_input: PairVoiceInput,
    leader_voice: int,
    follower_voice: int,
    middle_voice: int,
    top_voice: int,
    leader_grid: TransformedGrid,
    follower_grid: TransformedGrid,
    spec: EpisodeSpec,
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    phrase_start: float,
    phrase_end: float,
    func_row: tuple[str, ...] | None = None,
) -> tuple[
    SolverResult, SolverResult, SolverResult,
    list[tuple[Fraction, Fraction]], int, int,
] | None:
    """Approach A (OD-1, #0081): co-optimise the three consort voices JOINTLY
    rather than solving the outer pair and layering the middle reactively. The
    outer voices keep the very inputs the pair solve would use; the interior
    voice is built on the merged outer grid (no skeleton, D005) and solved as a
    CO-EQUAL contender — so it is never the reactive afterthought #0081 shows
    falling silent. The three are ordered top-to-bottom by their register anchor
    (the voice-crossing contract). The middle's soft knot window widens
    (2 -> 4 -> 7) until the joint DP is feasible, exactly as the pair escalates
    its follower window.

    Returns (leader_result, follower_result, middle_result,
    middle_grid_positions, middle_open_deg, middle_open_oct), or None when the
    joint DP is infeasible even at a full-octave middle window — the caller then
    falls back to the pair solve + reactive layer (D015), so a 3-voice rep
    always renders and the 2-voice corpus is untouched."""
    (open_deg, open_oct, mid_base_pos, pl_low, pl_high,
     grid_positions, knots, mid_chord) = _build_middle_grid(
        middle_voice=middle_voice, leader_grid=leader_grid,
        follower_grid=follower_grid, spec=spec, key=key,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    def _solve_joint(window: int) -> dict[int, SolverResult] | None:
        middle_input: PairVoiceInput = PairVoiceInput(
            rhythm_grid=grid_positions, knots=knots,
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            is_above=(middle_voice == top_voice), base_pos=mid_base_pos,
            chord_tones_per_beat=mid_chord, figure_targets=None,
            knot_window=window, knot_pull=EPISODE_SOFT_KNOT_PULL,
            knot_soft_last=True,
        )
        by_voice: dict[int, PairVoiceInput] = {
            leader_voice: leader_input,
            follower_voice: follower_input,
            middle_voice: middle_input,
        }
        ordered_voices: list[int] = sorted(
            by_voice, key=lambda v: by_voice[v].base_pos, reverse=True,
        )
        functions, tessitura = _joint_functions_and_tessitura(
            func_row=func_row, by_voice=by_voice, ordered_voices=ordered_voices,
        )
        trio: tuple[SolverResult, ...] | None = solve_episode_joint(
            voices=[by_voice[v] for v in ordered_voices],
            metre=metre, mode=mode,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            functions=functions, tessitura_targets=tessitura,
            harmonic_grid=(harmonic_grid if functions is not None else None),
            frame_key=(key if functions is not None else None),
        )
        if trio is None:
            return None
        return {
            ordered_voices[i]: trio[i] for i in range(len(ordered_voices))
        }

    escalated: tuple[dict[int, SolverResult], int] | None = (
        _solve_with_window_escalation(solve=_solve_joint)
    )
    if escalated is None:
        return None
    by_result, window = escalated
    if window > EPISODE_SOFT_KNOT_WINDOW:
        get_tracer().trace_decision(
            f"L2e Episode: joint-3 solve widened the middle knot window to "
            f"{window} to clear a pinned conflict (#0081/#0054)"
        )
    # The middle's REALISED grid (the realiser's own): a lead / follower middle
    # keeps the merged outer grid built above (byte-identical), but a scheduled
    # walking / filler middle (F4b) computes its own heterogeneous grid (FD-10),
    # so the renderer must zip degrees / pitch_levels against it -- not the input
    # merged grid the cells no longer match.
    mid_result: SolverResult = by_result[middle_voice]
    mid_grid: list[tuple[Fraction, Fraction]] = (
        list(mid_result.grid) if mid_result.grid is not None else grid_positions
    )
    return (
        by_result[leader_voice], by_result[follower_voice],
        mid_result, mid_grid, open_deg, open_oct,
    )


# ---------------------------------------------------------------------------
# Interior voice for the deterministic stamps (cadence / development entry)
# ---------------------------------------------------------------------------
#
# #0081: the consort's interior voice was silent not only in episode reps (fixed
# by the joint-3 solve) but in every deterministic stamp — the cadence renders
# two voices, and a development (stretto) entry states the subject in two voices
# and leaves the third silent. The fix reuses the surviving frozen-fold solver
# (OD-1: a voice that is legitimately PRIOR — a cadence's structural outer pair,
# a subject statement — is frozen context, and the free interior voice is solved
# against it). `layer_interior_voice` is that one shared free-line-vs-frozen
# solve, taking the two prior voices as raw rendered lines (degrees + register),
# so the cadence and entry renderers fill the interior without duplicating the
# episode machinery.


def _interior_range_and_octave(
    compass: tuple[int, int], opening_degree: int, key: str,
    target_centre: float | None = None,
) -> tuple[int, int, int]:
    """Spec-free analogue of `_pl_range_and_octave` for a stamp interior voice
    (no EpisodeSpec register/opening_octave): choose the anchor octave that
    places `opening_degree` nearest `target_centre` (the register the interior
    should sit in — the mean of the frozen outer voices, so the interior lands
    BETWEEN them rather than crossing the bass), clamped into the instrument
    compass. Falls back to the compass centre when no target is given."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    lo_midi, hi_midi = compass
    centre: float = (
        max(float(lo_midi), min(float(hi_midi), target_centre))
        if target_centre is not None else (lo_midi + hi_midi) / 2.0
    )
    candidates: list[int] = sorted(
        range(1, 9),
        key=lambda o: abs(
            diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            ) - centre
        ),
    )
    for widen in range(0, 25):
        lo_w: int = lo_midi - widen
        hi_w: int = hi_midi + widen
        for o in candidates:
            midi: int = diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            )
            if lo_w <= midi <= hi_w:
                pl_lo, pl_hi = compute_diatonic_bounds(
                    lo=lo_w, hi=hi_w, root_pc=root_pc, mode=mode,
                    opening_degree=opening_degree, opening_octave=o,
                )
                return pl_lo, pl_hi, o
    assert False, (
        f"No anchor octave for degree {opening_degree} in compass {compass} "
        f"key {key!r}"
    )


def _midi_to_diatonic_pos(
    midi: int, degree: int, root_pc: int, scale: tuple[int, ...],
) -> int:
    """Invert `diatonic_pos_to_midi` for a note known to sit on `degree`: the
    diatonic position `o * 7 + (degree - 1)` whose realised MIDI is `midi`."""
    for o in range(0, 11):
        pos: int = o * 7 + (degree - 1)
        if diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) == midi:
            return pos
    assert False, (
        f"No diatonic octave maps degree {degree} to midi {midi} "
        f"(root_pc {root_pc})"
    )


def _outer_at_onset(o: InteriorOuter, onset: Fraction) -> tuple[int, int]:
    """The (degree, realised diatonic position) of frozen outer `o` SOUNDING at
    `onset` -- its last attack at or before the onset (sustain-aware), the same
    vertical the checker reads at a common offset. The onset is a position on
    the merged grid the outers built, so an at-or-before attack always exists."""
    idx: int = 0
    for i, (on, _dur) in enumerate(o.grid_positions):
        if on > onset:
            break
        idx = i
    return o.degrees[idx], o.base_pos + o.pitch_levels[idx]


def _consonant_interior_knot_pl(
    outers: list[InteriorOuter],
    onset: Fraction,
    mid_base_pos: int,
    open_deg: int,
    pl_low: int,
    pl_high: int,
    mode: str,
    chord_tones: frozenset[int],
    imperfect_against: InteriorOuter | None = None,
) -> int:
    """The interior pitch level (offset from `mid_base_pos`) to PIN the knot at
    `onset` to: the level nearest the register anchor (pl 0) whose degree is
    consonant against EVERY frozen outer sounding there, oriented by realised
    register (#0100).

    `imperfect_against` (the chordal boundary invariant, #0080): when given, the
    pinned vertical must also be an IMPERFECT consonance (a third / sixth, not a
    unison / octave / fifth) against that one outer sounding here. A span's
    boundary chord pinned imperfect against the bass cannot start or end a
    parallel PERFECT into the adjacent stamp — the same imperfect-endpoint
    invariant the figuration renderer uses to keep its span/cadence seams
    parallel-clean. When no level is both consonant-against-all and imperfect-
    against that outer, the imperfect requirement is dropped (D015: realise, the
    checker owns the residue) rather than failing to pin a knot.

    The interior knots were formerly hard-pinned to pl 0 -- the local tonic
    (`open_deg`) -- blind to the outer voices' verticals. At a pre-dominant
    cadence opening (the iv/IV soprano on degree 4 over a degree-4 bass) the
    tonic interior lands a bare perfect fourth UNDER the frozen soprano on the
    strong downbeat: an unprepared R015 dissonance the single-voice solve only
    prices, never avoids, because the knot is hard. Choosing the pinned vertical
    consonant at source (D008) removes the clang the price could not.

    Orientation is by realised diatonic position (`mid_base_pos + p` vs the
    outer's `base_pos + pl`), so an outer above is read top-down and one below
    bottom-up -- exactly the (upper, lower) the checker judges. Ties (equal
    distance from the anchor) prefer the lower level, then a chord tone, both
    deterministic (A005). When no level clears every outer (a vertical no single
    interior pitch can make consonant) the anchor pl 0 is the backstop -- the
    solve and the checker then own the residue (D015), never an abort."""
    sounding: list[tuple[int, int]] = [
        _outer_at_onset(o=o, onset=onset) for o in outers
    ]

    def _consonant_at(p: int) -> bool:
        interior_pos: int = mid_base_pos + p
        interior_deg: int = ((open_deg - 1 + p) % 7) + 1
        for outer_deg, outer_pos in sounding:
            if outer_pos == interior_pos:
                continue  # unison/octave doubling: consonant by definition
            if outer_pos > interior_pos:
                dissonant: bool = _vertical_dissonant(
                    upper_degree=outer_deg, lower_degree=interior_deg, mode=mode,
                )
            else:
                dissonant = _vertical_dissonant(
                    upper_degree=interior_deg, lower_degree=outer_deg, mode=mode,
                )
            if dissonant:
                return False
        return True

    candidates: list[int] = sorted(
        range(pl_low, pl_high + 1),
        key=lambda p: (
            abs(p),
            p,
            0 if (((open_deg - 1 + p) % 7) + 1) in chord_tones else 1,
        ),
    )
    consonant: list[int] = [p for p in candidates if _consonant_at(p)]
    if not consonant:
        return 0

    def _imperfect_at(p: int) -> bool:
        # True iff this interior level is an imperfect consonance (degree class
        # not a unison/octave/fifth, PERFECT_INTERVAL_CLASSES) against the
        # designated outer sounding here, oriented by realised register.
        assert imperfect_against is not None
        interior_pos: int = mid_base_pos + p
        interior_deg: int = ((open_deg - 1 + p) % 7) + 1
        outer_deg, outer_pos = _outer_at_onset(o=imperfect_against, onset=onset)
        if outer_pos > interior_pos:
            up_d, lo_d = outer_deg, interior_deg
        else:
            up_d, lo_d = interior_deg, outer_deg
        return (up_d - lo_d) % 7 not in PERFECT_INTERVAL_CLASSES

    if imperfect_against is not None:
        imperfect: list[int] = [p for p in consonant if _imperfect_at(p)]
        if imperfect:
            consonant = imperfect

    # Among the (consonant, optionally imperfect) levels nearest the anchor,
    # prefer a chord tone.
    consonant.sort(
        key=lambda p: (
            abs(p),
            0 if (((open_deg - 1 + p) % 7) + 1) in chord_tones else 1,
            p,
        ),
    )
    return consonant[0]


def interior_outer_from_line(
    voice: int,
    raw_line: list[tuple[Fraction, int, int, Fraction]],
    key: str,
) -> InteriorOuter:
    """Build a frozen `InteriorOuter` from a rendered raw line of
    (onset, natural_midi, degree, duration) tuples — the form the cadence and
    entry renderers carry before chromatic spelling. The diatonic positions are
    recovered from the natural MIDI + degree, so spacing/crossing against the
    interior voice are measured on the pitches that will actually sound."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    line: list[tuple[Fraction, int, int, Fraction]] = sorted(
        raw_line, key=lambda t: t[0],
    )
    positions: list[int] = [
        _midi_to_diatonic_pos(midi=nat, degree=deg, root_pc=root_pc, scale=scale)
        for _onset, nat, deg, _dur in line
    ]
    base_pos: int = positions[0]
    return InteriorOuter(
        voice=voice,
        degrees=tuple(deg for _o, _n, deg, _d in line),
        pitch_levels=tuple(p - base_pos for p in positions),
        grid_positions=tuple((onset, dur) for onset, _n, _d, dur in line),
        opening_degree=line[0][2],
        base_pos=base_pos,
    )


def layer_interior_voice(
    outers: list[InteriorOuter],
    interior_voice: int,
    interior_compass: tuple[int, int],
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    top_voice: int,
    phrase_start: float = 0.0,
    phrase_end: float = 1.0,
    register_target_midi: int | None = None,
    boundary_imperfect_against: InteriorOuter | None = None,
) -> list[Note]:
    """Solve a free voice against the frozen prior voices `outers` and return
    its spelled Notes. The voice rides the MERGED grid of the outers (so every
    realised outer vertical lands on one of its positions), opens/closes on its
    register anchor (pl 0, the line free, D005), and is solved by the frozen-fold
    single-voice solver with oriented intervals — the SAME solve the episode
    middle uses, so the line is real moving counterpoint, not a static chord pad.
    Always sounds: hard solve preferred, the guaranteed-feasible relaxation as
    the D015 backstop.

    `register_target_midi` chooses the band the voice is anchored in. None (the
    default) anchors it on the MEAN realised pitch of the outers, so it sits
    BETWEEN them — the interior-voice case (a consort middle, a cadence/entry
    inner voice, #0081). A chordal upper voice instead sits ABOVE the continuo
    bass, so the chordal renderer passes its own high/mid register target and the
    voice is anchored there rather than collapsing onto the bass.

    `boundary_imperfect_against` (the chordal seam invariant, #0080): when given,
    the voice's open/close knots are pinned to a chord tone IMPERFECT against that
    outer (the bass), so the span's boundary verticals between this voice and the
    bass are a third/sixth, never a perfect — a span boundary then cannot start or
    end a parallel perfect into the adjacent stamp (the figuration model's
    imperfect-endpoint invariant, applied to the chordal top voice). None (the
    default) keeps the historic consonant-only pin, byte-identical."""
    open_deg: int = MIDDLE_VOICE_ANCHOR_DEGREE
    root_pc, _mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    # Anchor the voice in its register target. The default is the register the
    # outer voices occupy (their mean realised pitch), so an interior voice sits
    # BETWEEN them and does not cross the bass when the cadence places the bass
    # high (#0081); a caller placing a voice above the frozen context (a chordal
    # upper voice) passes an explicit target so it is seated in its own band.
    if register_target_midi is not None:
        target_centre: float = float(register_target_midi)
    else:
        outer_midis: list[int] = [
            diatonic_pos_to_midi(pos=o.base_pos + pl, root_pc=root_pc, scale=scale)
            for o in outers for pl in o.pitch_levels
        ]
        target_centre = sum(outer_midis) / len(outer_midis)
    pl_low, pl_high, open_oct = _interior_range_and_octave(
        compass=interior_compass, opening_degree=open_deg, key=key,
        target_centre=target_centre,
    )
    mid_base_pos: int = open_oct * 7 + (open_deg - 1)

    span_end: Fraction = max(
        o.grid_positions[-1][0] + o.grid_positions[-1][1] for o in outers
    )
    onsets: list[Fraction] = sorted(
        {on for o in outers for on, _d in o.grid_positions}
    )
    grid_positions: list[tuple[Fraction, Fraction]] = [
        (on, (onsets[i + 1] if i + 1 < len(onsets) else span_end) - on)
        for i, on in enumerate(onsets)
    ]
    mid_chord: list[frozenset[int]] = [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=on), frame_key=key,
        )
        for on, _dur in grid_positions
    ]
    # Pin each interior knot to a vertical consonant against the frozen outers
    # there (#0100), not blindly the tonic anchor (pl 0). A pre-dominant cadence
    # opening put the tonic-pinned interior a bare fourth under the frozen
    # soprano on the downbeat -- an unprepared R015 clang the single-voice solve
    # could only price, never dodge, because the knot is hard. The degree (from
    # the anchor + pl) stays inside the interior's band; only the level moves.
    open_knot_pl: int = _consonant_interior_knot_pl(
        outers=outers, onset=grid_positions[0][0], mid_base_pos=mid_base_pos,
        open_deg=open_deg, pl_low=pl_low, pl_high=pl_high, mode=mode,
        chord_tones=mid_chord[0], imperfect_against=boundary_imperfect_against,
    )
    close_knot_pl: int = _consonant_interior_knot_pl(
        outers=outers, onset=grid_positions[-1][0], mid_base_pos=mid_base_pos,
        open_deg=open_deg, pl_low=pl_low, pl_high=pl_high, mode=mode,
        chord_tones=mid_chord[-1], imperfect_against=boundary_imperfect_against,
    )
    knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=grid_positions[0][0],
            degree=((open_deg - 1 + open_knot_pl) % 7) + 1,
            pitch_level=open_knot_pl,
        ),
        EpisodeKnot(
            onset=grid_positions[-1][0],
            degree=((open_deg - 1 + close_knot_pl) % 7) + 1,
            pitch_level=close_knot_pl,
        ),
    ]
    neighbours: list[FrozenNeighbour] = []
    for o in outers:
        res: SolverResult = SolverResult(
            degrees=o.degrees, pitch_levels=o.pitch_levels,
            total_cost=0.0, cost_breakdown=tuple({} for _ in o.pitch_levels),
        )
        neighbours.append(_frozen_outer_neighbour(
            result=res, source_grid=o.grid_positions,
            target_grid=grid_positions, opening_degree=o.opening_degree,
            base_pos=o.base_pos, middle_base_pos=mid_base_pos,
            is_above=(o.voice == top_voice),
        ))

    def _solve_interior(window: int) -> SolverResult | None:
        return solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=tuple(neighbours),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            soft_last_window=window, soft_last_pull=EPISODE_SOFT_KNOT_PULL,
            oriented_intervals=True, cadence_strong_consonance=True,
        )

    escalated: tuple[SolverResult, int] | None = (
        _solve_with_window_escalation(solve=_solve_interior)
    )
    result: SolverResult | None = (
        escalated[0] if escalated is not None else None
    )
    if result is None:
        result = solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=tuple(neighbours),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            hard_constraints=False, soft_last_window=_FULL_OCTAVE_KNOT_WINDOW,
            soft_last_pull=EPISODE_SOFT_KNOT_PULL, oriented_intervals=True,
        )
    assert result is not None, (
        f"Interior voice {interior_voice} found no line even relaxed "
        f"(grid of {len(grid_positions)} positions)"
    )

    midis: list[int] = [
        diatonic_pos_to_midi(pos=mid_base_pos + pl, root_pc=root_pc, scale=scale)
        for pl in result.pitch_levels
    ]
    onset_list: list[Fraction] = [on for on, _d in grid_positions]
    spelled: list[int] = spell_lines(
        lines=[(midis, onset_list)], grid=harmonic_grid,
    )[0]
    notes: list[Note] = []
    for (on, dur), pl, pitch in zip(grid_positions, result.pitch_levels, spelled):
        notes.append(Note(
            pitch=pitch, onset=on, duration=dur, voice=interior_voice,
            degree=((open_deg - 1 + pl) % 7) + 1,
        ))
    return notes
