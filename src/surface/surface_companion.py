"""The continuo RH companion -- ONE monophonic arpeggiated inner voice (continuo_realization.md S4).

`companion_line` breaks the bar's chord as an ASCENDING run of quavers over each strong-beat slot
(the arpeggiated-quaver idiom the corpus mining chose: the middle voice of 3-voice Baroque textures
moves at quaver/semiquaver currency, ~3 notes/bar, faster than the bass -- never the block minims of
the first cut). It is seated strictly between the placed bass (floor) and the sounding lead (ceiling),
clamped to the companion's planning band, and voiced CLEAN AT SOURCE through the L017 authority
(`is_parallel_perfect_pair`): no parallel perfect with either line on ANY quaver, and -- on a STRONG
beat -- consonant with both (R015 tests strong beats only, so an off-beat arpeggio tone may pass
freely, staying a chord tone of the slot). `render_surface` only WARNS, so prevention is the
producer's (D010: generators prevent). It is bass-gated: when the outer lines close so the middle band
is too tight, the companion RESTS, with a re-entry margin so a wobbling bass does not flicker (S7). No
degrading fallback: no legal seat -> a rest. Pure/deterministic (A005).

DEFERRED (S4): the SCALAR/running idiom (Bach's inner voice, ~53% stepwise) -- it needs weak-beat
passing (non-chord) tones the chord-tone voicer does not yet emit; the arpeggiated idiom stays within
chord tones and lands first.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.constants_piece import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import HarmonicGrid
from figuration._skeleton import PosMidi, key_pos_midi
from figuration.arioso_voicing import _seats_in_range
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.metre import is_strong_beat_onset

from surface.surface_types import RawNote, SurfaceFrame

_CLEAR_BELOW: int = 3           # min semitones the companion sits above the bass (anti-mud)
_CLEAR_ABOVE: int = 3           # min semitones below the lead (keep the tune clear)
_LINE_ROOM: int = 4             # min band width (semitones) the companion needs to exist
_REENTER_MARGIN: int = 3        # extra room to RE-ENTER after a rest -- hysteresis (S7)
_ARP_QUAVER: Fraction = Fraction(1, 8)   # the companion's arpeggiation currency (a quaver)
_ARP_QUAVERS_PER_SLOT: int = 2  # ascending chord-tone quavers per strong-beat slot, then rest (ear-tunable)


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
    sounding note (no prev vertical) is trivially clean."""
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


def _natural_chord_degrees(*, slot, local_key: str) -> list[int]:
    """The chord's NATURAL tones as 1-based degrees (pc directly in the slot chord) -- NOT the raised
    leading tone (which `chord_tone_degrees` also returns). An inner continuo voice never doubles the
    leading tone: its natural form would false-relate (R014) against the melody's RAISED form -- the
    veto runs on raw natural midi (a clean unison), but spell_lines raises the melody and not the
    companion, so they diverge after spelling. Excluding the raised degree is both the R014 fix and the
    classic voice-leading rule (do not double the leading tone in an accompaniment voice)."""
    pcs = natural_scale_pcs(key=local_key)
    return [d for d in range(1, 8) if pcs[d - 1] in slot.chord_pcs]


def _seat_candidates(*, slot, local_key: str, floor: int, ceiling: int, pos_midi: PosMidi) -> list[int]:
    """Every natural chord-tone position strictly inside (floor, ceiling) -- the companion's candidate
    seats for one quaver, before the consonance/parallel filter."""
    cands: list[int] = []
    for degree in _natural_chord_degrees(slot=slot, local_key=local_key):
        cands.extend(_seats_in_range(
            degree=degree, local_key=local_key, lo=floor, hi=ceiling, pos_midi=pos_midi,
        ))
    return cands


def _arp_pick(
    *, cands: list[int], prev_c: int | None, bass: int, lead: int,
    prev_bass: int | None, prev_lead: int | None, pos_midi: PosMidi, on_strong: bool,
) -> int | None:
    """The next ASCENDING chord tone above prev_c (wrapping to the lowest at the ceiling) that is
    clean: no parallel perfect with either line (L017), and -- on a strong beat -- consonant with both
    (R015; a weak-beat arpeggio tone need only be a chord tone of the slot). None -> a rest."""
    if prev_c is None:
        order: list[int] = sorted(cands, key=pos_midi)
    else:
        above = sorted((p for p in cands if pos_midi(p) > prev_c), key=pos_midi)
        below = sorted((p for p in cands if pos_midi(p) <= prev_c), key=pos_midi)
        order = above + below
    for pos in order:
        midi: int = pos_midi(pos)
        if on_strong and (not _consonant(a=midi, b=bass) or not _consonant(a=midi, b=lead)):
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
    seam: tuple[int, int, int] | None = None,
) -> list[RawNote]:
    """The RH companion: an ascending broken-chord run of quavers over each strong-beat slot, seated
    between the bass floor and lead ceiling (clamped to its planning band), voiced clean at source and
    bass-gated to rest with a re-entry margin. `seam` is the previous span's tail (companion, bass, lead)
    the first note vetoes against across the stateless render_surface seam (#0122). Returns RawNotes."""
    band_lo, band_hi = ranges[companion_voice]
    metre = frame.melody_frame.metre
    out: list[RawNote] = []
    prev_c: int | None = seam[0] if seam is not None else None
    prev_bass: int | None = seam[1] if seam is not None else None
    prev_lead: int | None = seam[2] if seam is not None else None
    sounding: bool = seam is not None
    for slot_onset, slot_dur, bass_midi, _bass_deg in bass:
        local_key: str = frame.melody_frame.local_keys[_bar_index(onset=slot_onset, frame=frame)]
        pos_midi: PosMidi = key_pos_midi(local_key)
        slot = slot_at(grid=grid, onset=slot_onset)
        for j in range(min(_ARP_QUAVERS_PER_SLOT, int(slot_dur / _ARP_QUAVER))):
            onset = slot_onset + j * _ARP_QUAVER
            lead_m: int | None = _lead_midi_at(lead=lead, onset=onset)
            floor: int = max(bass_midi + _CLEAR_BELOW, band_lo)
            ceiling: int = min(lead_m - _CLEAR_ABOVE, band_hi) if lead_m is not None else band_hi
            need: int = _LINE_ROOM + (0 if sounding else _REENTER_MARGIN)
            if lead_m is None or ceiling - floor < need:
                sounding = False
                continue
            chosen: int | None = _arp_pick(
                cands=_seat_candidates(slot=slot, local_key=local_key, floor=floor, ceiling=ceiling, pos_midi=pos_midi),
                prev_c=prev_c, bass=bass_midi, lead=lead_m, prev_bass=prev_bass, prev_lead=prev_lead,
                pos_midi=pos_midi, on_strong=is_strong_beat_onset(onset, metre),
            )
            if chosen is None:
                sounding = False
                continue
            companion_midi: int = pos_midi(chosen)
            out.append((onset, _ARP_QUAVER, companion_midi, (chosen % 7) + 1))
            prev_c, prev_bass, prev_lead, sounding = companion_midi, bass_midi, lead_m, True
    return out
