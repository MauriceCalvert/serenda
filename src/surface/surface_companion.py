"""The continuo RH companion -- ONE monophonic inner voice (continuo_realization.md S4).

`companion_line` seats a single chord-tone line in the MIDDLE band, on the bass's metrical pulse
grid, strictly between the placed bass (floor) and the sounding lead (ceiling), clamped to the
companion's own planning band. It is voiced CLEAN AT SOURCE: consonant with both outer lines and
forming no parallel perfect with either, through the L017 authority (`is_parallel_perfect_pair`) --
`render_surface` only WARNS on a residual parallel, so prevention is the producer's (D010:
generators prevent, never repair). It is bass-gated: when the outer lines close so the middle band
is too tight, the companion RESTS, with a re-entry margin so a wobbling bass does not make it
flicker per pulse (S7). No degrading fallback: no legal seat -> a rest, never a residual parallel or
dissonance. Pure/deterministic (A005): a function of the lead, the bass, the grid and the frame.

DEFERRED (S4): a strong-beat dissonance modelled as a step-resolved SUSPENSION. This first cut
rejects any candidate dissonant with either outer line, so the companion is fully consonant -- it
rests under a melodic appoggiatura rather than aching with it; suspensions come after the audition.
"""
from __future__ import annotations

from checker.piece_checker import is_parallel_perfect_pair
from common.constants_piece import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import HarmonicGrid
from figuration._skeleton import PosMidi, key_pos_midi
from figuration.arioso_voicing import _seats_in_range, chord_tone_degrees
from theory.grid_harmony import slot_at

from surface.surface_types import RawNote, SurfaceFrame

_CLEAR_BELOW: int = 3       # min semitones the companion sits above the bass (anti-mud)
_CLEAR_ABOVE: int = 3       # min semitones below the lead (keep the tune clear)
_LINE_ROOM: int = 4         # min band width (semitones) the companion needs to exist
_REENTER_MARGIN: int = 3    # extra room to RE-ENTER after a rest -- hysteresis (S7)


def _lead_midi_at(*, lead: list[RawNote], onset) -> int | None:
    """The lead MIDI sounding AT onset (the last lead note starting at/before onset); None before
    the lead's first note begins."""
    sounding: int | None = None
    for note_onset, _dur, midi, _deg in sorted(lead):
        if note_onset <= onset:
            sounding = midi
        else:
            break
    return sounding


def _consonant(*, a: int, b: int) -> bool:
    """True if the vertical interval between MIDI a and b is a consonance (R015 consonant set)."""
    return abs(a - b) % 12 in PIECE_CONSONANT_SEMITONE_CLASSES


def _no_parallel(*, prev: int | None, cand: int, prev_partner: int | None, partner: int) -> bool:
    """True if prev->cand over prev_partner->partner is NOT a parallel perfect (L017). A first
    sounding pulse (no prev vertical) is trivially clean."""
    if prev is None or prev_partner is None:
        return True
    return not is_parallel_perfect_pair(a1=prev, b1=prev_partner, a2=cand, b2=partner)


def _bar_index(*, onset, frame: SurfaceFrame) -> int:
    """The 0-based index into frame.melody_frame.local_keys for the bar containing onset."""
    mf = frame.melody_frame
    idx: int = int(onset / mf.bar_length) - (mf.start_bar - 1)
    assert 0 <= idx < len(mf.local_keys), (
        f"continuo companion: onset {onset} maps to bar index {idx} outside the frame's "
        f"{len(mf.local_keys)} bars -- the bass pulse grid disagrees with the frame"
    )
    return idx


def _seat_candidates(*, slot, local_key: str, floor: int, ceiling: int, pos_midi: PosMidi) -> list[int]:
    """Every chord-tone position strictly inside (floor, ceiling) -- the companion's candidate seats
    for one pulse, before the consonance/parallel filter."""
    cands: list[int] = []
    for degree in chord_tone_degrees(slot=slot, local_key=local_key):
        cands.extend(_seats_in_range(
            degree=degree, local_key=local_key, lo=floor, hi=ceiling, pos_midi=pos_midi,
        ))
    return cands


def _pick_seat(
    *, cands: list[int], prev_c: int | None, bass: int, lead: int,
    prev_bass: int | None, prev_lead: int | None, pos_midi: PosMidi,
) -> int | None:
    """The nearest-to-prev candidate that is consonant with BOTH outer lines and forms no parallel
    perfect with either (L017). None if every candidate is refused -> the companion rests here."""
    ordered: list[int] = sorted(
        cands, key=lambda p: abs(pos_midi(p) - prev_c) if prev_c is not None else 0,
    )
    for pos in ordered:
        midi: int = pos_midi(pos)
        if not _consonant(a=midi, b=bass) or not _consonant(a=midi, b=lead):
            continue
        if not _no_parallel(prev=prev_c, cand=midi, prev_partner=prev_bass, partner=bass):
            continue
        if not _no_parallel(prev=prev_c, cand=midi, prev_partner=prev_lead, partner=lead):
            continue
        return pos
    return None


def companion_line(
    *, lead: list[RawNote], bass: list[RawNote], frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], companion_voice: int,
) -> list[RawNote]:
    """The RH companion: one chord-tone line on the bass's pulse grid, seated strictly between the
    bass floor and lead ceiling (clamped to its planning band), voiced clean at source and bass-gated
    to rest with a re-entry margin. Returns the companion's RawNotes (may be sparse where it rests)."""
    band_lo, band_hi = ranges[companion_voice]
    out: list[RawNote] = []
    prev_c: int | None = None
    prev_lead: int | None = None
    prev_bass: int | None = None
    sounding: bool = False
    for onset, dur, bass_midi, _bass_deg in bass:
        local_key: str = frame.melody_frame.local_keys[_bar_index(onset=onset, frame=frame)]
        lead_m: int | None = _lead_midi_at(lead=lead, onset=onset)
        floor: int = max(bass_midi + _CLEAR_BELOW, band_lo)
        ceiling: int = min(lead_m - _CLEAR_ABOVE, band_hi) if lead_m is not None else band_hi
        need: int = _LINE_ROOM + (0 if sounding else _REENTER_MARGIN)
        if lead_m is None or ceiling - floor < need:
            sounding = False
            continue
        pos_midi: PosMidi = key_pos_midi(local_key)
        cands: list[int] = _seat_candidates(
            slot=slot_at(grid=grid, onset=onset), local_key=local_key,
            floor=floor, ceiling=ceiling, pos_midi=pos_midi,
        )
        chosen: int | None = _pick_seat(
            cands=cands, prev_c=prev_c, bass=bass_midi, lead=lead_m,
            prev_bass=prev_bass, prev_lead=prev_lead, pos_midi=pos_midi,
        )
        if chosen is None:
            sounding = False
            continue
        companion_midi: int = pos_midi(chosen)
        out.append((onset, dur, companion_midi, (chosen % 7) + 1))
        prev_c, prev_lead, prev_bass, sounding = companion_midi, lead_m, bass_midi, True
    return out
