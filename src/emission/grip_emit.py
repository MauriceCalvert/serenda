"""emission.grip_emit -- the spell-and-emit tail's GRIP CHANNEL (G3d, `docs/Tier3_Design/scarlatti_grips/design.md`
S3.1-S3.2).

A grip tone is struck WITH its part's line note: same voice, same onset, same duration (lockstep), never a step of
the line. It is minted here, after the lines are spelled, as a marked ``Note`` (``grip=True``) at the pitch
``theory.grip_spelling.grip_pitch`` gives against the lines' finished spelling -- the slot window's mode. It never
enters ``spell_lines``, so it can never move a line pitch (a grip's natural inside that call would suppress a line's
raise in the window and rewrite the melody). Its DEGREE is the caller's (the chord letter, ``theory.chord_letters``).
"""
from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from common.domain_line_plan import RawNote
from theory.grid_harmony import slot_at
from theory.grip_spelling import grip_pitch


def line_attacks(lines: Sequence[tuple[int, Sequence[RawNote], Sequence[int]]]) -> list[tuple[Fraction, int, int]]:
    """(onset, natural, spelled pitch) of every line note, any voice, from ``spelled_lines``' result."""
    return [(onset, natural, pitch) for _v, items, pitches in lines
            for (onset, _d, natural, _g), pitch in zip(items, pitches)]


def window_pitch(*, natural: int, onset: Fraction, attacks: Sequence[tuple[Fraction, int, int]],
                 grid: HarmonicGrid) -> int:
    """The sounding pitch of a grip tone of *natural* at *onset*: the window mode of the line *attacks* in its slot.
    The ONE window builder the emission and the grip search's preview share (G3d S6.6: sounding == preview)."""
    slot = slot_at(grid=grid, onset=onset)
    window = tuple(a for a in attacks if slot.start <= a[0] < slot.end)
    return grip_pitch(natural=natural, onset=onset, slot=slot, window_lines=window)


def grip_notes(
    *, grips: Mapping[int, Sequence[RawNote]], lines: Sequence[tuple[int, Sequence[RawNote], Sequence[int]]],
    grid: HarmonicGrid,
) -> list[Note]:
    """Each grip tone of *grips* (voice -> (onset, duration, natural MIDI, degree)) as a marked Note, voices ascending.

    *lines* is ``emission.emit.spelled_lines``' result: (voice, raw tuples, spelled pitches). A grip tone must sit on a
    line note of its own voice at exactly its onset and duration, at a natural MIDI other than that line note's (a
    unison is not a grip); either fault names the producer that planned it. Its pitch is the window mode of every
    line note, any voice, attacked in its slot's window."""
    attacks: list[tuple[Fraction, int, int]] = line_attacks(lines)
    line_at: dict[tuple[int, Fraction], RawNote] = {(voice, n[0]): n for voice, items, _p in lines for n in items}
    notes: list[Note] = []
    for voice, tones in sorted(grips.items()):
        for onset, dur, natural, degree in tones:
            line: RawNote | None = line_at.get((voice, onset))
            assert line is not None and line[1] == dur, (
                f"grip tone (natural {natural}, voice {voice}, onset {onset}, duration {dur}) has no line note of its "
                f"voice at that onset and duration (found {line}): a grip is struck and released WITH its line note "
                f"(lockstep, G3d S1.1) -- the grip planner placed it off the line")
            assert natural != line[2], (
                f"grip tone (natural {natural}, voice {voice}, onset {onset}) sits on its own line note's natural "
                f"MIDI: a unison is no grip tone -- the grip candidates must exclude the line's pitch (S6.5)")
            pitch: int = window_pitch(natural=natural, onset=onset, attacks=attacks, grid=grid)
            notes.append(Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=degree, grip=True))
    return notes
