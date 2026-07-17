"""The surface primitives' construction contracts (surface_algebra.md S6).

Each family ships a construction contract -- an `ensure` on its DOMAIN invariant, asserted at the
mint point -- so a downstream symptom (a weird sonority ten bars later) becomes a LOCAL, named
failure at the source. This is the single biggest lever against the arioso-style mole-whack: a melody
note ensures it is in the singing band; an accompaniment tone ensures it is a chord tone of its slot;
the voicing ensures no parallel it introduced survives (logged, matching the arioso/realizer emit tail
whose voicer keeps the smoothest candidate when none is perfectly clean, the checker the final word).
The contracts are FALSIFIABLE: the surface tests feed a band-violating melody and a non-chord-tone
accompaniment straight to these and assert they raise.
"""
from __future__ import annotations

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import HarmonicGrid, Note
from theory.grid_harmony import slot_at

from surface.surface_types import RawNote, RawVoices, SurfaceFrame


def assert_lead_in_band(*, lead: list[RawNote], frame: SurfaceFrame) -> None:
    """Every lead note sits in the singing band [mel_low, mel_high] (S6). A note outside it is a
    born-out-of-register melody bug -- fix the deployment/frame at source, never fold the pitch."""
    lo: int = frame.melody_frame.mel_low
    hi: int = frame.melody_frame.mel_high
    for onset, _dur, midi, _deg in lead:
        assert lo <= midi <= hi, (
            f"surface lead note MIDI {midi} at {onset} is outside the singing band [{lo}, {hi}] -- the "
            f"deployment seated the melody out of register; fix the deployment/frame at source (S6)"
        )


def assert_accompaniment_chord_tones(*, lower: RawVoices, grid: HarmonicGrid) -> None:
    """Every accompaniment tone is a chord tone of its slot (S6): its natural pc is in the slot chord,
    or one below it (the raised-leading-tone warrant the spelling layer resolves, matching
    chord_tone_degrees). A non-chord accompaniment tone is a voicing bug, named here at the source."""
    for voice, notes in lower.items():
        for onset, _dur, midi, _deg in notes:
            slot = slot_at(grid=grid, onset=onset)
            pc: int = midi % 12
            assert pc in slot.chord_pcs or (pc + 1) % 12 in slot.chord_pcs, (
                f"surface accompaniment voice {voice} note MIDI {midi} (pc {pc}) at {onset} is not a "
                f"chord tone of {sorted(slot.chord_pcs)} nor a raised leading tone -- fix the voicer (S6)"
            )


def introduced_parallels(*, lead: list[RawNote], lower: RawVoices, lead_voice: int) -> list:
    """The parallel-perfect faults between the lead and each accompaniment voice, via the L017 authority
    (S6). Returned for the caller to LOG (the arioso voicer keeps the smoothest candidate when none is
    perfectly clean; the piece_checker is the backstop), never a silent private predicate."""
    lead_notes: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=lead_voice, degree=g) for o, d, m, g in lead
    ]
    faults: list = []
    for voice, notes in lower.items():
        acc_notes: list[Note] = [
            Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in notes
        ]
        faults.extend(find_pair_parallels(lead_notes, acc_notes, lead_voice, voice))
    return faults
