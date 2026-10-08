"""A voice read as its LINE -- the one reading of `Note.voice` every line reader shares (L017), bar the two part kinds.

A voice is monophonic EXCEPT for an equal-duration double-stop: a chord, the duetto's pseudo-third
voice (duetto_genre.md S3.3a, `episode.pseudo_third`). Its LOWEST member is the head -- the real
line, the same head convention the engraver uses (`output.chord_group`); the added upper members are
chord members, not steps of the line. Collapsing each co-onset group to its head leaves one strictly
monophonic line per voice.

Two readers need exactly this reading and must never disagree about it: the piece checker, whose
vertical checks read the head (`checker.piece_checker_timeline._split_by_voice`), and the
dissonance-artefact detector (`theory.artefact_detect`), whose approach/departure geometry is a
question about a LINE. The piece checker's two PART kinds deliberately do NOT read it (the parts core's
K9d, `checker.part_slices._top_line`): they read a part by its TOP, the parts census's reading, so the
checker and the census ruler measure fusion and collision alike; the other line readers are unchanged. Read as successive notes, a chord member has its partner for a neighbour, so
adjacency fails and the tone is misnamed; and every member gets a label of its own, two labels at
one instant in one voice (finding #0378). It lives in `theory` because the detector sits below
`checker` (A009) and may not import it.
"""

from common.domain import Note


def _chord_head(*, group: list[Note], voice: int) -> Note:
    """The melodic representative of a co-onset group: its lowest-pitch member. A one-note group
    returns that note unchanged, so a voice with no chords reads exactly as its notes.

    A genuine chord is co-onset AND equal-duration. A co-onset group of UNEQUAL durations is a
    partial overlap -- the D008 renderer bug -- not a chord, and it stays loud."""
    dur: int = group[0].duration.ticks
    assert all(n.duration.ticks == dur for n in group), (
        f"voice {voice} has co-onset notes of unequal duration at onset {group[0].onset} -- that "
        f"is a partial overlap, not a chord; a voice is monophonic apart from an equal-duration "
        f"double-stop; fix the renderer (D008)"
    )
    return min(group, key=lambda n: n.pitch)


def _line(*, voice: int, vnotes: list[Note]) -> list[Note]:
    """One voice's notes, already onset-sorted, as its line: chords collapsed to their heads, and
    every remaining overlap refused."""
    heads: list[Note] = []
    i: int = 0
    while i < len(vnotes):
        j: int = i
        while j < len(vnotes) and vnotes[j].onset.ticks == vnotes[i].onset.ticks:
            j += 1
        heads.append(_chord_head(group=vnotes[i:j], voice=voice))
        i = j
    for prev, nxt in zip(heads, heads[1:]):
        assert prev.onset.ticks + prev.duration.ticks <= nxt.onset.ticks, (
            f"overlapping notes in voice {voice} at onsets {prev.onset} and {nxt.onset} -- a "
            f"voice is monophonic apart from an equal-duration double-stop; fix the renderer (D008)"
        )
    return heads


def voice_lines(*, notes: list[Note]) -> dict[int, list[Note]]:
    """Per voice, its line: onset-sorted, each co-onset chord collapsed to its head, any other
    overlap refused.

    Every returned line is strictly monophonic (`onset + duration <= next onset`), so whatever is
    anchored one-per-note on it -- a checker's vertical, an artefact label -- cannot overlap
    within a voice. The caller's list and notes are not mutated."""
    grouped: dict[int, list[Note]] = {}
    for n in notes:
        grouped.setdefault(n.voice, []).append(n)
    return {
        voice: _line(voice=voice, vnotes=sorted(vnotes, key=lambda n: (n.onset.ticks, n.pitch)))
        for voice, vnotes in grouped.items()
    }
