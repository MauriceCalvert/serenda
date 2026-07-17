"""Continuo realization -- the ACCOMPANY producer for the 3-voice continuo texture (continuo_realization.md S3).

`continuo_realize` builds the two LOWER voices of the continuo texture: a narrow root bass (voice 2
-- the bar chord's ROOT seated low, the shared `root_bass_pulses`) and ONE RH companion (voice 1,
the middle line, `surface_companion.companion_line`). `render_surface` deploys the soprano lead
(voice 0) and co-spells all three in a single `spell_and_emit` (continuo_realization.md S2.6); this
producer returns only `{companion, bass}`, register-ordered (0 > 1 > 2). The injected `voicer` is
inert (the bass root fixes its one note; the companion runs its own at-source veto), kept on the
ACCOMPANY interface. Pure/deterministic (A005): a function of the lead, the grid and the frame.
"""
from __future__ import annotations

from common.domain import HarmonicGrid, Note
from figuration._skeleton import PosMidi, _root_degree_in_frame, key_pos_midi
from figuration.arioso_voicing import _ARIOSO_BASS_TARGET_MIDI, _seat_degree
from figuration.gait_renderer import _strong_beat_offsets
from theory.grid_harmony import slot_at

from surface.surface_companion import companion_line
from surface.surface_types import RawNote, RawVoices, SurfaceFrame

_LEAD_VOICE: int = 0
_COMPANION_VOICE: int = 1
_BASS_VOICE: int = 2


def _sounding_pitch_at(*, placed: list[Note], voice: int, onset) -> int | None:
    """The pitch of `voice` sounding AT onset in the already-placed piece (the last note of that voice
    starting at/before onset); None if the voice has no note by then."""
    earlier: list[Note] = [n for n in placed if n.voice == voice and n.onset <= onset]
    return max(earlier, key=lambda n: n.onset).pitch if earlier else None


def _seam_seed(*, placed: list[Note]) -> tuple[int, int, int] | None:
    """The previous span's tail vertical (companion, bass, lead) the companion vetoes its first note
    against across the stateless render_surface seam (#0122). None on the first span (no companion yet)."""
    companions: list[Note] = [n for n in placed if n.voice == _COMPANION_VOICE]
    if not companions:
        return None
    last: Note = max(companions, key=lambda n: n.onset)
    prev_bass: int | None = _sounding_pitch_at(placed=placed, voice=_BASS_VOICE, onset=last.onset)
    prev_lead: int | None = _sounding_pitch_at(placed=placed, voice=_LEAD_VOICE, onset=last.onset)
    if prev_bass is None or prev_lead is None:
        return None
    return (last.pitch, prev_bass, prev_lead)


def root_bass_pulses(
    *, span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], bass_voice: int,
) -> list[RawNote]:
    """The bar chord's ROOT seated low (near `_ARIOSO_BASS_TARGET_MIDI`, inside the bass band),
    re-struck on each metrical pulse and held to the next -- the shared root-bass line (A007:
    `bass_line` and `continuo_realize` both build their bass here). Pure/deterministic."""
    mf = frame.melody_frame
    lo, hi = ranges[bass_voice]
    out: list[RawNote] = []
    for i in range(span.bars):
        bar_start = (mf.start_bar - 1 + i) * mf.bar_length
        bar_end = bar_start + mf.bar_length
        local_key: str = mf.local_keys[i]
        pos_midi: PosMidi = key_pos_midi(local_key)
        slot = slot_at(grid=grid, onset=bar_start)
        root_deg: int = _root_degree_in_frame(slot=slot, frame_key=local_key)
        bass_pos: int = _seat_degree(
            degree=root_deg, local_key=local_key, target_midi=_ARIOSO_BASS_TARGET_MIDI,
            inst_low=lo, inst_high=hi,
        )
        midi: int = pos_midi(bass_pos)
        degree: int = (bass_pos % 7) + 1
        pulses: list = [bar_start + o for o in _strong_beat_offsets(mf.bar_length, mf.metre)]
        ends = pulses[1:] + [bar_end]
        for onset, end in zip(pulses, ends):
            out.append((onset, end - onset, midi, degree))
    return out


def continuo_realize(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer, placed: list[Note] = (),
) -> RawVoices:
    """The continuo lower voices: a narrow root bass (voice 2) and one middle RH companion (voice 1),
    the companion voice-led (hard veto, L017) against BOTH the lead and the bass, and against the
    previous span's tail (`placed` -> the seam seed, #0122). `voicer` is inert, kept on the ACCOMPANY
    interface (surface_algebra.md S4.4)."""
    bass: list[RawNote] = root_bass_pulses(
        span=span, frame=frame, grid=grid, ranges=ranges, bass_voice=_BASS_VOICE,
    )
    companion: list[RawNote] = companion_line(
        lead=lead, bass=bass, frame=frame, grid=grid, ranges=ranges, companion_voice=_COMPANION_VOICE,
        seam=_seam_seed(placed=list(placed)),
    )
    return {_BASS_VOICE: bass, _COMPANION_VOICE: companion}
