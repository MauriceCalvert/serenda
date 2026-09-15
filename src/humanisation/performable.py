"""The playability guard on the performance passes: refuse a shaped note-set the
instrument cannot sound as written.

Two clauses, because two different things are true at two points in the pipeline.

**A voice may never re-attack a pitch that is still sounding**
(`assert_no_stolen_note`). One key, one string, one finger: no instrument can do
it, and MIDI cannot even express it. The writer emits `note_on(B)` and then
`note_off(A)` for that key, so the sampler's release silences B, which sounds for
a handful of ticks instead of its length -- the click the ear reports as a
"clipped note" and cannot place. This holds for EVERY render, so it guards the
final event list at the writer, after the chord roll and the consort played-length
pass. (Consort fills are refused above 1 at load since finding #0382, so the fill
can no longer make this overlap; the guard stays for whatever else moves a note.)

**The humanisation pass must not overlap a voice at all**
(`assert_performable`). The composed voices are monophonic and the mechanical
`.mid` has no same-voice overlap anywhere; the performance shaping may lean,
breathe and detach, but it may not invent a held note. That is the stronger
clause and it guards the humanisation layer's input and output.

Nothing here repairs anything: a violation means a model produced an
unperformable note and the model is what gets fixed (L021; capping is illegal).
"""
from fractions import Fraction
from typing import Protocol, Sequence

from common.constants import (
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_TICKS_PER_WHOLE,
)
from common.note_event import midi_name


class PerformedNote(Protocol):
    """The slice of a note this guard reads -- satisfied by the layer's
    `SourceNote` input, its `HumanisedNote` output, and the writer's
    `NoteEvent` (whose voice field is named `channel`, so the writer adapts),
    so one guard covers the pass end to end."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


def _where(onset: Fraction, bar_length: Fraction, metre: tuple[int, int]) -> str:
    bar: int = int(onset / bar_length) + 1
    beat: float = float((onset % bar_length) / Fraction(1, metre[1])) + 1.0
    return f"bar {bar} beat {beat:.2f}"


def _ticks(value: Fraction) -> int:
    return int(value * HUMANISATION_TICKS_PER_WHOLE)


def _by_voice(notes: Sequence[PerformedNote]) -> dict[int, list[PerformedNote]]:
    groups: dict[int, list[PerformedNote]] = {}
    for note in notes:
        groups.setdefault(note.voice, []).append(note)
    for group in groups.values():
        group.sort(key=lambda n: (n.onset, n.pitch))
    return groups


def _overruns(group: list[PerformedNote]) -> list[tuple[PerformedNote, Fraction]]:
    """Every note in one voice still sounding at the next attack, paired with
    that attack's onset. Notes sharing an onset (a same-onset pair inside one
    voice) are not each other's successor -- both are measured against the next
    STRICTLY greater onset, so a chord member is never read as a collision."""
    onsets: list[Fraction] = sorted({n.onset for n in group})
    successor: dict[Fraction, Fraction] = {
        onset: onsets[i + 1] for i, onset in enumerate(onsets[:-1])
    }
    return [
        (note, successor[note.onset])
        for note in group
        if note.onset in successor
        and note.onset + note.duration > successor[note.onset]
    ]


def _pitches_at(group: list[PerformedNote], onset: Fraction) -> frozenset[int]:
    return frozenset(n.pitch for n in group if n.onset == onset)


def _overrun_message(note: PerformedNote, successor: Fraction, stolen: bool,
                     stage: str, where: str) -> str:
    overrun: Fraction = note.onset + note.duration - successor
    why: str = (
        f"The SAME pitch re-attacks there, so the writer emits its note_on BEFORE "
        f"this note_off and the sampler's release silences the new note after only "
        f"those {_ticks(overrun)} ticks -- the audible click."
        if stolen else
        "The voice is monophonic, so this is a note no player could hold."
    )
    return (
        f"humanisation {stage}: voice {note.voice} {midi_name(note.pitch)} at "
        f"{where} is still sounding {_ticks(overrun)} ticks after the next attack "
        f"in its own voice. {why} Fix the model that set this played length; "
        f"never trim the note at the writer."
    )


def _assert_audible(note: PerformedNote, stage: str, where: str) -> None:
    assert note.onset >= 0, (
        f"humanisation {stage}: voice {note.voice} {midi_name(note.pitch)} has a "
        f"negative onset {note.onset}. A timing model shifted it before the start "
        f"of the piece; bound the shift in the model, never clamp it here."
    )
    assert note.duration >= HUMANISATION_MIN_DURATION_WHOLE, (
        f"humanisation {stage}: voice {note.voice} {midi_name(note.pitch)} at "
        f"{where} sounds {_ticks(note.duration)} ticks ({note.duration} whole) -- "
        f"below the {HUMANISATION_MIN_DURATION_WHOLE} floor, so it is a click, not "
        f"a note. Whatever shortened it (articulation gate, notes inegales, a mix "
        f"fill) is what to fix."
    )


def _assert_distinct(group: list[PerformedNote], stage: str, bar_length: Fraction,
                     metre: tuple[int, int]) -> None:
    seen: set[tuple[Fraction, int]] = set()
    for note in group:
        key: tuple[Fraction, int] = (note.onset, note.pitch)
        assert key not in seen, (
            f"humanisation {stage}: voice {note.voice} has two "
            f"{midi_name(note.pitch)} at the same tick, "
            f"{_where(note.onset, bar_length, metre)}. One note_off ends both, so "
            f"the second is inaudible; a model collapsed two distinct onsets."
        )
        seen.add(key)


def assert_no_stolen_note(notes: Sequence[PerformedNote], bar_length: Fraction,
                          metre: tuple[int, int], stage: str) -> None:
    """Refuse a re-attack of a pitch that is still sounding in the same voice --
    the one overlap no instrument and no sampler can render. Overlap ACROSS a
    pitch change is left alone here (a chord roll may stagger one); no consort
    `fill` makes one since finding #0382."""
    for group in _by_voice(notes).values():
        for note, successor in _overruns(group):
            assert note.pitch not in _pitches_at(group, successor), (
                _overrun_message(note, successor, True, stage,
                                 _where(note.onset, bar_length, metre)))


def assert_performable(notes: Sequence[PerformedNote], bar_length: Fraction,
                       metre: tuple[int, int], stage: str) -> None:
    """Refuse a note-set the humanisation pass could not have played: an
    inaudible length, a negative onset, two notes of one voice on one tick, or
    ANY same-voice overlap. `stage` names the side ("input" / "output")."""
    for group in _by_voice(notes).values():
        _assert_distinct(group, stage, bar_length, metre)
        for note in group:
            _assert_audible(note, stage, _where(note.onset, bar_length, metre))
        for note, successor in _overruns(group):
            assert False, _overrun_message(
                note, successor, note.pitch in _pitches_at(group, successor),
                stage, _where(note.onset, bar_length, metre))
