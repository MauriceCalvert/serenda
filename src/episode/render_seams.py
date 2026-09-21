"""Seam / boundary and dominant-pedal helpers for the episode renderer.

The end-side seam contract (#0008) keeps an episode's final vertical from
completing a D013 parallel into the next stamp's opening; the dominant-pedal
helpers realise a prep-zone span as a held bass (Phase H item 4).
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    Scoring,
)
from common.treatment_table import pedal_type
from episode.episode_planner_octaves import nearest_register_octave
from episode.episode_solver import (
    EpisodeKnot,
    SolverResult,
)
from episode.render_grids import _snap_pl_to_degree
from episode.render_knots import _slot_root_third_degrees
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import (
    chord_degrees_in_frame,
    natural_scale_pcs,
    slot_at,
)
from tracer import NULL_TRACER, Tracer
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)


def _seam_safe_final_pl(
    base_pl: int,
    opening_degree: int,
    base_pos: int,
    other_final_midi: int,
    next_self_midi: int,
    next_other_midi: int,
    chord_tiers: tuple[frozenset[int], ...],
    pl_bounds: tuple[int, int],
    root_pc: int,
    scale: tuple[int, ...],
) -> int | None:
    """End-side seam contract (#0008): the nearest pitch level to
    *base_pl* (snap radius, earlier tiers first) whose final vertical
    against *other_final_midi* does not complete a D013 parallel into
    the next span's opening (next_self over next_other, same voice
    order as self/other). Octave alternatives cannot help -- interval
    class is octave-invariant -- so escaping the veto means changing
    the DEGREE, and the tiers keep that change harmonic (root/third,
    full chord, any degree). None when every candidate is vetoed."""
    lo, hi = pl_bounds
    for tier in chord_tiers:
        candidates: list[int] = sorted(
            {
                _snap_pl_to_degree(
                    pl=base_pl, desired_degree=d,
                    opening_degree=opening_degree,
                )
                for d in tier
            },
            key=lambda c: (abs(c - base_pl), c),
        )
        for cand in candidates:
            if not lo <= cand <= hi:
                continue
            cand_midi: int = diatonic_pos_to_midi(
                pos=base_pos + cand, root_pc=root_pc, scale=scale,
            )
            if not is_parallel_perfect_pair(
                a1=cand_midi, b1=other_final_midi,
                a2=next_self_midi, b2=next_other_midi,
            ):
                return cand
    return None


def _end_seam_chord_tiers(
    harmonic_grid: HarmonicGrid,
    onset: Fraction,
    frame_key: str,
) -> tuple[frozenset[int], ...]:
    """Degree tiers for the end-seam veto, mirroring the #0017
    re-derivation's relaxation: root/third, full chord, any degree."""
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
    return (
        _slot_root_third_degrees(slot=slot, frame_key=frame_key),
        chord_degrees_in_frame(slot=slot, frame_key=frame_key),
        frozenset(range(1, 8)),
    )


def _end_seam_follower_knots(
    f_knots: list[EpisodeKnot],
    leader_final_midi: int,
    next_leader_midi: int,
    next_follower_midi: int,
    lower_opening: int,
    follower_base_pos: int,
    pl_low: int,
    pl_high: int,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    bar_length: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[EpisodeKnot]:
    """End-side seam contract for the last repetition's follower
    (#0008): when the episode's final vertical would complete a D013
    parallel into the next stamp's opening, the follower's final knot
    moves to the nearest chord-tone pitch level that breaks the pair
    (the leader's final is its own knot -- moving one voice suffices).
    Unresolvable seams are traced and left to the checker (D015)."""
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    last: EpisodeKnot = f_knots[-1]
    final_midi: int = diatonic_pos_to_midi(
        pos=follower_base_pos + last.pitch_level,
        root_pc=root_pc, scale=scale,
    )
    if not is_parallel_perfect_pair(
        a1=leader_final_midi, b1=final_midi,
        a2=next_leader_midi, b2=next_follower_midi,
    ):
        return f_knots
    safe: int | None = _seam_safe_final_pl(
        base_pl=last.pitch_level,
        opening_degree=lower_opening,
        base_pos=follower_base_pos,
        other_final_midi=leader_final_midi,
        next_self_midi=next_follower_midi,
        next_other_midi=next_leader_midi,
        chord_tiers=_end_seam_chord_tiers(
            harmonic_grid=harmonic_grid, onset=last.onset,
            frame_key=frame_key,
        ),
        pl_bounds=(pl_low, pl_high),
        root_pc=root_pc, scale=scale,
    )
    bar: int = int(last.onset / bar_length) + 1
    if safe is None or safe == last.pitch_level:
        tracer.trace_decision(
            f"L2e Episode bar {bar}: end-seam veto unresolved -- every "
            f"candidate completes the parallel; left to the checker "
            f"(#0008)"
        )
        return f_knots
    out: list[EpisodeKnot] = list(f_knots)
    out[-1] = EpisodeKnot(
        onset=last.onset,
        degree=((lower_opening - 1 + safe) % 7) + 1,
        pitch_level=safe,
    )
    tracer.trace_decision(
        f"L2e Episode bar {bar}: follower final knot pl "
        f"{last.pitch_level} -> {safe} vetoes the seam parallel into "
        f"the next stamp (#0008)"
    )
    return out


def _prep_runs(harmonic_grid: HarmonicGrid) -> list[tuple[Fraction, Fraction]]:
    """The grid's maximal CONTIGUOUS dominant-prep runs, in order.

    A run is the build-up itself: successive prep slots with no gap between them, however
    many chords they spell (a V/V slot and the V slot after it are one build-up, not two).
    Two prep slots separated by a non-prep one are two runs, and are never joined."""
    runs: list[tuple[Fraction, Fraction]] = []
    for s in sorted(harmonic_grid.slots, key=lambda slot: slot.start):
        if not s.is_dominant_prep:
            continue
        if runs and runs[-1][1] == s.start:
            runs[-1] = (runs[-1][0], s.end)
            continue
        runs.append((s.start, s.end))
    return runs


def prep_zone(
    *,
    harmonic_grid: HarmonicGrid,
    onset: Fraction,
    lo: Fraction,
    hi: Fraction,
) -> tuple[Fraction, Fraction]:
    """The dominant-prep run containing *onset*, clipped to the episode's own [lo, hi).

    THE HOLD OWNS THE WHOLE STRETCH (operator ruling on #0465). A dominant pedal is a
    ZONE-level device, so everything about it -- which pitch, how long it sounds -- is
    decided once for the whole build-up and every repetition inside it sounds THAT note.
    Reading the anchor off each repetition's own opening slot instead is what let one
    build-up seat two pedal pitches: a V/V slot and the V slot after it need not name the
    same local key, and the pedal degree is taken in the slot's local key.

    Clipping to the episode is not a tidy-up: the run is a fact about the HARMONY and may
    start before this episode or run past it into the cadence that follows, while the pedal
    is a note this episode emits and R016 bounds every episode note to its own span."""
    zone: tuple[Fraction, Fraction] | None = next(
        ((run_lo, run_hi) for run_lo, run_hi in _prep_runs(harmonic_grid)
         if run_lo <= onset < run_hi), None)
    assert zone is not None, (
        f"onset {onset} lies in no dominant-prep run of the harmonic grid, but its caller "
        f"already judged the repetition a prep rep (_span_is_dominant_prep). The two read "
        f"the same slots, so they cannot disagree unless the grid changed between them")
    return max(zone[0], lo), min(zone[1], hi)


def _span_is_dominant_prep(
    harmonic_grid: HarmonicGrid,
    start: Fraction,
    end: Fraction,
) -> bool:
    """True iff every slot overlapping [start, end) is dominant prep."""
    assert start < end, (
        f"an empty or inverted span [{start}, {end}) has no slots to read: a prep test on it "
        f"answers nothing. The caller built the window -- render_repetition_frame asserts the "
        f"rep opens inside its episode, so a span reaching here unguarded is a new caller")
    covered: bool = False
    for s in harmonic_grid.slots:
        if s.end <= start or s.start >= end:
            continue
        covered = True
        if not s.is_dominant_prep:
            return False
    return covered


def _pedal_anchor(
    spec: EpisodeSpec,
    key: str,
    span_start: Fraction,
    follower_voice: int,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[int, int]:
    """(degree, octave) of the dominant pedal pitch for a prep span
    (extracted from _pedal_follower for the end-seam veto, #0008 --
    the pedal pitch is fixed, so the seam contract must know it
    before the leader's tail knot is built)."""
    slot = slot_at(grid=harmonic_grid, onset=span_start)
    degree_index: int = (
        4 if pedal_type(name="pedal_dominant") == "dominant" else 0
    )
    pedal_pc: int = natural_scale_pcs(key=slot.local_key)[degree_index]
    frame_pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    assert pedal_pc in frame_pcs, (
        f"dominant pedal pc {pedal_pc} of {slot.local_key!r} is not "
        f"diatonic to the episode frame {key!r}"
    )
    degree: int = frame_pcs.index(pedal_pc) + 1

    lo, hi = spec.register[follower_voice]
    inst = scoring.assignments[follower_voice]
    lo = max(lo, inst.sounding_low)
    hi = min(hi, inst.sounding_high)
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    def pedal_midi(octave: int) -> int:
        return diatonic_pos_to_midi(pos=octave * 7 + (degree - 1), root_pc=root_pc, scale=scale)

    # The pedal sits in the LOWEST octave its band holds. The episode band is a register
    # target at least a fifth wide (episode_planner_register._MIN_REGISTER_WIDTH), not an
    # octave, so it need not hold the pedal's pitch class at all (#0438: B in a 48..58 band
    # for E major). Then the octave is the one the episode's own octave authority gives every
    # other pitch the band omits: nearest the band (episode_planner_octaves).
    in_band: list[int] = [o for o in range(1, 9) if lo <= pedal_midi(o) <= hi]
    octave: int = in_band[0] if in_band else nearest_register_octave(
        sem_off=pedal_midi(0) - 12, reference=(lo + hi) / 2, reg_lo=lo, reg_hi=hi,
        compass=(inst.sounding_low, inst.sounding_high),
    )
    assert octave >= 0, (
        f"no octave inside the {inst.name} compass ({inst.sounding_low}, {inst.sounding_high}) places "
        f"the dominant pedal (degree {degree} of {key!r}) within an octave of register ({lo}, {hi})"
    )
    return degree, octave


def _pedal_follower(
    spec: EpisodeSpec,
    key: str,
    zone_start: Fraction,
    span_start: Fraction,
    span_end: Fraction,
    follower_voice: int,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[SolverResult, TransformedGrid, int, int]:
    """Dominant pedal for the follower over one repetition of a prep span (item 4).

    ONE HELD NOTE, never a re-strike. The pedal root is read at *zone_start* -- the
    build-up's own opening, not this repetition's -- so every repetition of the zone
    sounds the same pitch and `hold_pedals` can merge them into the single note the
    device is. The corpus says that is what the note is: over the two-part inventions
    (`tools/probe_dominant_pedal.py`), a bass that parks on one pitch under a moving
    upper voice holds ONE note in 4 of 6 parks, and the two that re-strike carry two
    attacks across ~1.2 bars -- about one a bar, never one a beat or one a half-bar.
    Bach's one dominant park (BWV 774 b29) is a single note over 2.17 bars with the
    upper voice running 5.5 notes to the bar over it.

    The pedal's TYPE comes from the treatment table (v1_4 M7, OD-6): pedal_dominant
    declares pedal_type: dominant, which selects the 5th degree; a tonic pedal would
    select the 1st. The V/V slot sounds over the same pedal -- the classic
    dominant-pedal idiom, and the reason the anchor is the zone's and not the slot's.
    Returns (result, grid, opening_degree, opening_octave); the pitch level is zero so
    the anchor IS the pedal pitch."""
    degree, octave = _pedal_anchor(
        spec=spec, key=key, span_start=zone_start,
        follower_voice=follower_voice,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    assert span_start < span_end, (
        f"a pedal over the empty span [{span_start}, {span_end}) is no note at all; the "
        f"caller passed a repetition window that does not open before it closes")
    result: SolverResult = SolverResult(
        degrees=(degree,),
        pitch_levels=(0,),
        total_cost=0.0,
        cost_breakdown=({},),
    )
    grid: TransformedGrid = TransformedGrid(
        positions=((span_start, span_end - span_start),),
        knot_mask=(False,),
        transform_name="pedal_dominant",
    )
    return result, grid, degree, octave
