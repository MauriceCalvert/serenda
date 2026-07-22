"""Per-note melodic + metric + home-key-degree decoration (spec S1 ``tNoteDeco``).

Within each voice (ordered by offset): ``mel_interval`` = directed semitones to the
next same-voice note, ``contour`` up/down/same, ``leap_or_step`` (step iff |interval|
<= 2). ``beat_strength``/``on_beat`` from the note's position within its bar and the
meter. ``degree``/``inflection``/``pitch_class`` are relative to the catalogue HOME key
(local key is Tier 2). Pure + deterministic.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.decoration.music import beat_strength, degree
from analysis.decoration.rows import NoteRow

_STEP = 2       # semitones; <= a whole tone is a step, more is a leap


@dataclass(frozen=True)
class NoteDeco:
    note_id: int
    voice: str | None
    mel_interval: int | None
    leap_or_step: str | None
    contour: str | None
    beat_strength: float
    on_beat: int
    degree: int
    inflection: int
    pitch_class: int


def decorate_line(notes: list[NoteRow], tonic_pc: int, mode: str,
                  timenum: int, timeden: int) -> list[NoteDeco]:
    """One ``NoteDeco`` per note."""
    bar_start = _bar_starts(notes)
    by_voice: dict[str | None, list[NoteRow]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    out: list[NoteDeco] = []
    for voice_notes in by_voice.values():
        ordered = sorted(voice_notes, key=lambda n: (n.offset, n.midi))
        for i, n in enumerate(ordered):
            nxt = ordered[i + 1] if i + 1 < len(ordered) else None
            mel = (nxt.midi - n.midi) if nxt is not None else None
            deg, infl = degree(n.midi, tonic_pc, mode)
            pos = n.offset - bar_start[n.bar]
            beats = pos / (1.0 / timeden)
            out.append(NoteDeco(
                note_id=n.note_id, voice=n.voice, mel_interval=mel,
                leap_or_step=_leap_or_step(mel),
                contour=_contour(mel), beat_strength=beat_strength(pos, timenum, timeden),
                on_beat=int(abs(beats - round(beats)) < 1e-6),
                degree=deg, inflection=infl, pitch_class=n.midi % 12))
    return out


def _bar_starts(notes: list[NoteRow]) -> dict[int, float]:
    starts: dict[int, float] = {}
    for n in notes:
        if n.bar not in starts or n.offset < starts[n.bar]:
            starts[n.bar] = n.offset
    return starts


def _leap_or_step(mel: int | None) -> str | None:
    if mel is None:
        return None
    return "step" if abs(mel) <= _STEP else "leap"


def _contour(mel: int | None) -> str | None:
    if mel is None:
        return None
    return "up" if mel > 0 else "down" if mel < 0 else "same"
