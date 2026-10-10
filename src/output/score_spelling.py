"""One part's spelling, its LINE and its chord MEMBERS apart (notation_output.md S4; G3d design S7.3).

`spelling.spell_voice` reads a voice as a melody: its repeated-pitch shortcut looks at the note before, and its
rising-chromatic respell at the nearest note of the next onset. Fed every note of a voice that strikes chords, it
read a co-onset member as a melodic neighbour -- a member between two equal line notes broke the shortcut, and a
member a semitone above a flat-folded line note respelled it sharp. So a part is spelled in two readings of ONE
grouping (`theory.voice_line`, the line rule, L017): its LINE notes through `spell_voice`, each in its melodic
context; every other member through `spelling.spell_member`, by its own letter, with no neighbour rule. A voice
with no chord is all line, spelled exactly as before.
"""

from common.domain import Note
from output.spelling import spell_member, spell_voice
from theory.voice_line import voice_lines


def spell_part(*, notes: list[Note], voice: int) -> list[tuple[str, int, int]]:
    """(letter, alter, octave) per note of *notes* -- every note of ONE voice -- in the input's order."""
    assert all(n.voice == voice for n in notes), f"spell_part reads one voice ({voice}); got {notes!r}"
    line: list[Note] = voice_lines(notes=notes).get(voice, [])
    spelled = spell_voice(
        midis=[n.pitch for n in line],
        degrees=[n.degree for n in line],
        local_keys=[n.local_key for n in line],
        onsets=[n.onset for n in line],
        voice=voice,
    )
    of_line: dict[int, tuple[str, int, int]] = {id(n): s for n, s in zip(line, spelled)}
    return [
        of_line[id(n)] if id(n) in of_line
        else spell_member(midi=n.pitch, degree=n.degree, local_key=n.local_key, onset=n.onset, voice=voice)
        for n in notes
    ]
