"""The surface primitives' construction contracts (surface_algebra.md S6).

Each family ships a construction contract -- an `ensure` on its DOMAIN invariant, asserted at the
mint point -- so a downstream symptom (a weird sonority ten bars later) becomes a LOCAL, named
failure at the source. This is the single biggest lever against the arioso-style mole-whack: a melody
note ensures it is in the singing band; an accompaniment tone ensures it is a chord tone of its slot;
the voicing ensures no parallel it introduced survives (logged, matching the arioso/realizer emit tail
whose voicer keeps the smoothest candidate when none is perfectly clean, the checker the final word).
The contracts are FALSIFIABLE: the surface tests feed a band-violating melody and a non-chord-tone
accompaniment straight to these and assert they raise.

The GRIP family's contract (`assert_grips`, G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.6 item 5) runs on
the EMITTED notes: every grip tone sits on a planned onset (an eligible onset of a body span), the right hand's below
its line, the left hand's above its bass, a member of its slot chord (a right-hand tone may pass under a non-member
line note), holdable by its hand, on no key the other hand sounds, and sounding exactly the search's preview.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import HarmonicGrid, Note
from playability.playability_reach_model import ActuatorReach
from theory.grid_harmony import slot_at
from theory.voice_line import voice_lines, voice_members

from surface.surface_types import RawNote, RawVoices, SurfaceFrame


def assert_lead_in_band(*, lead: list[RawNote], frame: SurfaceFrame) -> None:
    """Every lead note sits in its bar's singing band [mel_low, mel_highs[bar]] (S6): the bar's ceiling
    keeps a semitone for the chromatic raise where a slot in the bar raises the top key, so a note
    passing here also passes the compass after spelling. A note outside it is a born-out-of-register
    melody bug -- fix the deployment/frame at source, never fold the pitch."""
    mf = frame.melody_frame
    lo: int = mf.mel_low
    span_start: Fraction = (mf.start_bar - 1) * mf.bar_length
    for onset, _dur, midi, _deg in lead:
        hi: int = mf.mel_highs[int((onset - span_start) // mf.bar_length)]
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
            assert pc in slot.chord_pcs or (pc + 1) % 12 in slot.chord_pcs, (  # lawcheck: L028 pitch-class wrap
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


def _grip_groups(notes: list[Note]) -> list[tuple[Note, tuple[Note, ...]]]:
    """(line note, its grip tones) for every group that strikes a grip tone, in (voice, onset) order: the line rule's
    own grouping (`theory.voice_line.voice_lines` / `voice_members`), never a second one."""
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=notes)
    return [(n, members[voice][n.onset.ticks]) for voice, line in sorted(voice_lines(notes=notes).items()) for n in line
            if any(m.grip for m in members[voice].get(n.onset.ticks, ()))]


def assert_grips(*, notes: list[Note], upper_voice: int, hands: dict[int, ActuatorReach], grid: HarmonicGrid,
                 preview: dict[tuple[int, int], tuple[int, ...]]) -> None:
    """The grip family's contract on its emitted notes (module docstring). *preview* maps (voice, onset ticks) of every
    PLANNED onset that strikes a grip to the pitches the search chose; *hands* each part's hand. Both ways: every
    emitted grip was chosen, and every chosen grip was emitted."""
    groups: list[tuple[Note, tuple[Note, ...]]] = _grip_groups(notes)
    lost: set[tuple[int, int]] = set(preview) - {(line.voice, line.onset.ticks) for line, _tones in groups}
    assert not lost, (
        f"the search chose grips at (voice, onset ticks) {sorted(lost)} that the emission does not strike -- a chosen "
        f"grip was lost between the search and the tail's grip channel; fix the hand-off, never drop the choice")
    for line, tones in groups:
        where: str = f"grip at voice {line.voice} onset {line.onset} on line note {line.pitch}"
        upper: bool = line.voice == upper_voice
        pitches: tuple[int, ...] = tuple(sorted(t.pitch for t in tones))
        assert (line.voice, line.onset.ticks) in preview, f"{where}: not a planned eligible onset of a body span"
        assert all(p < line.pitch if upper else p > line.pitch for p in pitches), (
            f"{where}: tones {pitches} must lie {'below the right hand' if upper else 'above the left hand'}'s line")
        assert hands[line.voice].can_hold(tuple(sorted(pitches + (line.pitch,)))), f"{where}: the hand cannot hold it"
        assert pitches == tuple(sorted(preview[(line.voice, line.onset.ticks)])), (
            f"{where}: sounds {pitches}, the search previewed {preview[(line.voice, line.onset.ticks)]} -- the preview "
            f"and the emission read different windows")
        chord = slot_at(grid=grid, onset=line.onset).chord_pcs
        assert all(p % 12 in chord for p in pitches) or (upper and line.pitch % 12 not in chord), (  # lawcheck: L028 pitch class
            f"{where}: tones {pitches} off the slot chord {sorted(chord)} under a member line note")
        end: int = line.onset.ticks + line.duration.ticks
        clash = [n for n in notes if n.voice != line.voice and n.pitch in pitches
                 and n.onset.ticks < end and n.onset.ticks + n.duration.ticks > line.onset.ticks]
        assert not clash, f"{where}: a key in both hands -- {clash[0]}"
