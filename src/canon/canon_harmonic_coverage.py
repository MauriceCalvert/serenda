"""Audit the sounding notes against the accompanied canon's harmonic plan."""

from collections import Counter

from canon.canon_bass_dissonance import bass_overlaps
from common.domain import HarmonicGrid, Note
from tracer import Tracer


def trace_harmonic_coverage(
    *, notes: list[Note], grid: HarmonicGrid, tracer: Tracer, bass_voice: int,
) -> None:
    """Report chord membership for every note in every slot it sounds through.

    An outside tone is a diagnostic, since passing tones and suspensions are
    legitimate. Count a held pitch again when the underlying harmony changes.
    """
    checked: Counter[int] = Counter()
    outside: Counter[int] = Counter()
    sustained: Counter[int] = Counter()
    for note in notes:
        for slot in grid.slots:
            if note.onset >= slot.end or note.onset + note.duration <= slot.start:  # lawcheck: L028 onset plus duration is the release in whole-note units
                continue
            checked[note.voice] += 1
            if note.pitch % 12 in slot.chord_pcs:  # lawcheck: L028 MIDI pitch reduced to pitch class in semitones
                continue
            outside[note.voice] += 1
            if note.onset < slot.start:
                sustained[note.voice] += 1
    for voice in sorted(checked):
        tracer.trace_decision(
            f"L3 Canon harmony voice {voice + 1}: {checked[voice]} note-slot checks, "
            f"{outside[voice]} outside the chord including "
            f"{sustained[voice]} sustained across a harmony change"
        )
    bass = sorted((note for note in notes if note.voice == bass_voice), key=lambda note: note.onset)
    upper = [note for note in notes if note.voice != bass_voice]
    for onset, pitch, chord, kind in bass_overlaps(
        grid=grid, bass=bass, upper=upper, indices=range(len(bass)),
    ):
        tracer.trace_decision(f"L3 Canon bass @{onset}: MIDI {pitch} over {chord}, {kind}")
