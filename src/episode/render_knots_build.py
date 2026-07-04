"""Knot construction and register placement for the episode renderer.

Split out of `episode.render_knots` for M008. Builds solver knots from a
sliced/transposed skeleton (`_build_knots`), shifts a whole line into range by a
diatonic seventh (`_octave_shift_if_needed`), and octave-relocates a follower so
its realised opening sits on the correct side of the leader (#0060,
`_uncrossed_opening_knots`). `render_knots` re-imports every name here, so
external importers of `episode.render_knots.<name>` resolve unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid
from episode.voice_leading import is_crossed
from theory.harmony import diatonic_pos_to_midi


def _build_knots(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    grid: TransformedGrid,
    final_degree: int | None = None,
    final_pl: int | None = None,
) -> list[EpisodeKnot]:
    """Build solver knots from skeleton degrees at knot positions.

    Iterates through grid.knot_mask.  For each True position, uses the
    next skeleton degree/pl.  Ensures first and last grid positions are
    always knots.

    If final_degree/final_pl are provided, the last grid position uses
    those instead of repeating the last skeleton degree.  This gives the
    solver a directional target for extended grids.
    """
    knots: list[EpisodeKnot] = []
    skel_idx: int = 0

    for pos_idx, ((onset, _dur), is_knot) in enumerate(
        zip(grid.positions, grid.knot_mask)
    ):
        if is_knot and skel_idx < len(degrees):
            knots.append(EpisodeKnot(
                onset=onset,
                degree=degrees[skel_idx],
                pitch_level=pitch_levels[skel_idx],
            ))
            skel_idx += 1

    # Ensure first position is a knot
    first_onset: Fraction = grid.positions[0][0]
    if not knots or knots[0].onset != first_onset:
        knots.insert(0, EpisodeKnot(
            onset=first_onset,
            degree=degrees[0],
            pitch_level=pitch_levels[0],
        ))

    # Ensure last position is a knot
    last_onset: Fraction = grid.positions[-1][0]
    if knots[-1].onset != last_onset:
        end_deg: int = final_degree if final_degree is not None else (
            degrees[-1] if skel_idx >= len(degrees) else degrees[skel_idx]
        )
        end_pl: int = final_pl if final_pl is not None else (
            pitch_levels[-1] if skel_idx >= len(pitch_levels) else pitch_levels[skel_idx]
        )
        knots.append(EpisodeKnot(
            onset=last_onset,
            degree=end_deg,
            pitch_level=end_pl,
        ))

    # Deduplicate by onset (keep first occurrence)
    seen: set[Fraction] = set()
    unique: list[EpisodeKnot] = []
    for k in knots:
        if k.onset not in seen:
            seen.add(k.onset)
            unique.append(k)
    knots = unique

    # Sort by onset
    knots.sort(key=lambda k: k.onset)

    assert len(knots) >= 2, (
        f"Need >= 2 knots, got {len(knots)} from {len(degrees)} degrees "
        f"and grid with {len(grid.positions)} positions"
    )
    return knots


def _octave_shift_if_needed(
    pitch_levels: tuple[int, ...],
    knots: list[EpisodeKnot],
    pl_low: int,
    pl_high: int,
) -> tuple[tuple[int, ...], list[EpisodeKnot]]:
    """Shift all pitch levels by +/-7 if any exceed the range.

    Tries shift=0 first.  If out of range, tries -7 then +7.
    Uses the shift with fewest out-of-range notes.
    """
    def out_of_range(shift: int) -> int:
        return sum(
            1 for pl in pitch_levels
            if not (pl_low <= pl + shift <= pl_high)
        )

    best_shift: int = 0
    best_oor: int = out_of_range(shift=0)

    for candidate in (-7, 7):
        oor: int = out_of_range(shift=candidate)
        if oor < best_oor:
            best_oor = oor
            best_shift = candidate

    if best_shift == 0:
        return pitch_levels, knots

    new_pls: tuple[int, ...] = tuple(pl + best_shift for pl in pitch_levels)
    new_knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=k.onset,
            degree=k.degree,
            pitch_level=k.pitch_level + best_shift,
        )
        for k in knots
    ]
    return new_pls, new_knots


def _uncrossed_opening_knots(
    f_knots: list[EpisodeKnot],
    leader_open_pos: int,
    follower_base_pos: int,
    follower_is_above: bool,
    root_pc: int,
    scale: tuple[int, ...],
    ceiling_midi: int,
    floor_midi: int,
) -> tuple[list[EpisodeKnot], int]:
    """Shift ALL of the follower's knots by whole octaves so its realised
    OPENING (`follower_base_pos + first-knot pl`) sits on the correct side of
    the leader's realised opening -- the upper-ROLE voice not below the
    lower-ROLE voice (R014/L004). This prevents a crossed SEED vertical at
    source (#0060): the seed is the hard continuity anchor the joint solve
    cannot move, so a crossing there persists (the follower sustains it) and
    neither the soft interior knots (#0054) nor the soft crossing cost
    (#0059) can clear it. Prevention here is deterministic (A005) and upstream
    of the solve, not a downstream fix (D008).

    A whole-octave shift preserves the follower's pitch classes and internal
    shape -- it only relocates its register, the #0015 register-continuity
    move. The shift is NOT clamped to the follower's nominal pl range: the
    joint solve widens its pl bounds to include every knot pl
    (`episode_solver._build`/`_voice_legal`), so the realised `base_pos + pl`
    opening is honoured and the stored `opening_octave` stays correct (the
    solved pls carry the shift).

    Ceiling-aware (#0066): a candidate shift is accepted only when EVERY
    shifted knot's realised pitch stays inside the follower's tessitura band
    `[floor_midi, ceiling_midi]` (`Instrument.planning_low/high`). The
    tessitura ceiling exists precisely to leave headroom for the figuration
    the joint solve lays over these knots (#0018); a knot pushed to the hard
    sounding ceiling would let that figure squeak off the top of the
    instrument (the A6 over an F1-F6 harpsichord this finding reports). When
    no octave shift uncrosses AND stays in band, the seed is left crossed
    (shift 0) so the soft crossing cost (#0059) absorbs it -- a logged
    crossing warning is strictly less bad than an off-instrument hard range
    error. Bounded to three octaves so a pathological inversion degrades
    rather than looping. Returns the (possibly shifted) knots and the applied
    shift (0 when already uncrossed, or when every uncrossing shift breaches
    the band)."""
    assert f_knots, "follower must have at least the opening knot"
    open_pl: int = f_knots[0].pitch_level
    open_pos: int = follower_base_pos + open_pl
    uncrossed: bool = not is_crossed(
        pos=open_pos, other_pos=leader_open_pos, pos_is_above=follower_is_above,
    )
    if uncrossed:
        return f_knots, 0

    def in_band(shift: int) -> bool:
        for k in f_knots:
            midi: int = diatonic_pos_to_midi(
                pos=follower_base_pos + k.pitch_level + shift,
                root_pc=root_pc, scale=scale,
            )
            if not (floor_midi <= midi <= ceiling_midi):
                return False
        return True

    direction: int = 7 if follower_is_above else -7
    shift: int = 0
    for k in range(1, 4):
        cand: int = k * direction
        cand_pos: int = follower_base_pos + open_pl + cand
        cand_ok: bool = not is_crossed(
            pos=cand_pos, other_pos=leader_open_pos,
            pos_is_above=follower_is_above,
        )
        if cand_ok and in_band(shift=cand):
            shift = cand
            break
    if shift == 0:
        return f_knots, 0

    shifted: list[EpisodeKnot] = [
        EpisodeKnot(onset=k.onset, degree=k.degree,
                    pitch_level=k.pitch_level + shift)
        for k in f_knots
    ]
    return shifted, shift
