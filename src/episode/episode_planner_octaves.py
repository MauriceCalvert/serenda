"""Octave assignment for episode skeleton voices.

Places each skeleton degree in the octave that keeps it inside the voice's
register while minimising leaps: the first note nearest the register
centre, each later note nearest the previous MIDI.  Split out of
episode_planner for M008 size.
"""
from __future__ import annotations

from common.constants import FULL_MIDI_RANGE, MIDDLE_VOICE_ANCHOR_DEGREE
from common.domain import PairedSkeleton
from theory.harmony import parse_key
from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES


# Octave search range: MIDI octave numbers scanned for a placement.
_OCTAVE_RANGE: range = range(0, 10)
# Register widening (semitones) when no in-bounds octave exists (a band
# narrower than an octave need not contain every diatonic degree).
_EXTENDED_MARGIN: int = 12


def nearest_register_octave(
    sem_off: int,
    reference: float,
    reg_lo: int,
    reg_hi: int,
    compass: tuple[int, int] | None = None,
) -> int:
    """Octave placing *sem_off* nearest *reference*, within register.

    Scans strictly in [reg_lo, reg_hi] first; if no octave fits (a tight
    compass narrower than an octave omits some pitch class), widens to
    [reg_lo - 12, reg_hi + 12].  Ties resolve to the lower octave number,
    matching the original in-line scan.  Returns -1 when even the widened
    scan finds nothing. *compass*, when given, bounds BOTH scans: a pitch the
    instrument cannot sound is never a candidate (#0438's dominant pedal).
    """
    c_lo, c_hi = compass if compass is not None else FULL_MIDI_RANGE
    best_oct: int = -1
    best_dist: float = float("inf")
    for o in _OCTAVE_RANGE:
        midi: int = sem_off + 12 * (o + 1)
        if not c_lo <= midi <= c_hi:
            continue
        if reg_lo <= midi <= reg_hi:
            dist: float = abs(midi - reference)
            if dist < best_dist or (dist == best_dist and o < best_oct):
                best_dist = dist
                best_oct = o
    if best_oct >= 0:
        return best_oct

    for o in _OCTAVE_RANGE:
        midi = sem_off + 12 * (o + 1)
        if not c_lo <= midi <= c_hi:
            continue
        if reg_lo - _EXTENDED_MARGIN <= midi <= reg_hi + _EXTENDED_MARGIN:
            dist = abs(midi - reference)
            if dist < best_dist or (dist == best_dist and o < best_oct):
                best_dist = dist
                best_oct = o
    return best_oct


def _assign_octaves(
    degrees: list[int] | tuple[int, ...],
    key: str,
    register: tuple[int, int],
) -> list[int]:
    """Assign octaves so notes fall within register (L025-compliant).

    First note: octave nearest register centre.
    Subsequent: octave nearest previous MIDI, within register.
    """
    assert len(degrees) > 0, "degrees must not be empty"
    reg_lo, reg_hi = register
    centre: float = (reg_lo + reg_hi) / 2.0
    root_pc, mode = parse_key(key=key)
    sem_table: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )

    octaves: list[int] = []
    prev_midi: int = 0

    # Octave convention: midi = root_pc + semitones + 12 * (octave + 1),
    # matching diatonic_pos_to_midi (the renderer, exordium writer, and
    # all planners). The earlier 12 * octave formula here was one octave
    # off from the renderer's interpretation of EpisodeSpec.opening_octave
    # -- masked while demo registers were wide, exposed by per-hand
    # registers asserting in compute_diatonic_bounds.
    for i, deg in enumerate(degrees):
        sem_off: int = root_pc + sem_table[deg]
        reference: float = centre if i == 0 else float(prev_midi)
        best_oct: int = nearest_register_octave(
            sem_off=sem_off, reference=reference, reg_lo=reg_lo, reg_hi=reg_hi,
        )
        assert best_oct >= 0, (
            f"No octave places degree {deg} "
            f"within extended register ({reg_lo - _EXTENDED_MARGIN}, "
            f"{reg_hi + _EXTENDED_MARGIN})"
        )
        octaves.append(best_oct)
        prev_midi = sem_off + 12 * (best_oct + 1)

    return octaves


def _compute_octaves(
    skeleton: PairedSkeleton,
    key: str,
    register: dict[int, tuple[int, int]],
    follower: int,
    lead_voice: int,
) -> dict[int, list[int]]:
    """Assign octaves for both voices of the skeleton."""
    octaves: dict[int, list[int]] = {}
    # The skeleton's two lines ride the episode's PLANNED pair: the lead and its
    # *follower*, the lead's companion (`common.imitative_parts.companion`, planned
    # once as `EpisodeSpec.follower_voice`; nvoice_parts.md S10.6 item 122) -- the
    # pair the renderer's `pair_other` reads back, so the two cannot disagree.

    if lead_voice in register:
        octaves[lead_voice] = _assign_octaves(
            degrees=list(skeleton.upper_degrees),
            key=key,
            register=register[lead_voice],
        )

    if follower in register:
        octaves[follower] = _assign_octaves(
            degrees=list(skeleton.lower_degrees),
            key=key,
            register=register[follower],
        )

    # A part outside the planned pair has no skeleton line (the interior-voice
    # layering that once read it is gone, `solver_path.py`'s 2026-06-28 note); it
    # takes an anchor octave on the tonic (degree 1) inside its own register, so
    # `opening_octave` still names every seated part. For two voices this loop is
    # empty (lead + follower already cover {0, 1}), so two-voice octaves are unchanged.
    for voice in sorted(register):
        if voice in octaves:
            continue
        octaves[voice] = _assign_octaves(
            degrees=[MIDDLE_VOICE_ANCHOR_DEGREE], key=key,
            register=register[voice],
        )

    return octaves
