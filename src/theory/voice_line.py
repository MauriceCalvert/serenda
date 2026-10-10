"""A voice read as its LINE -- the one reading of `Note.voice` every line reader shares (L017), bar the two part kinds.

A voice is monophonic EXCEPT for an equal-duration co-onset group: a chord struck by one part. Collapsing each group
to its LINE NOTE leaves one strictly monophonic line per voice; the group's other members sound with it but are never
steps of the line. THE LINE RULE (`_line_note`, one function; `docs/Tier3_Design/scarlatti_grips/design.md` S1.2):

- An UNMARKED group (no `Note.grip` member) reads its LOWEST member -- the reading every producer before G3d declares
  by placement (the duetto's pseudo-third double, duetto_genre.md S3.3a, `episode.pseudo_third`; the struck support;
  the arioso's struck octaves; the capriccio's sequence stacks) and the corpus readers rely on (a bowed double stop).
- A MARKED group (any GRIP TONE, `Note.grip`) has exactly one unmarked member, and that is its line note: the
  scarlatti right hand's line note sits on TOP of its grip tones, the left hand's bass at the bottom. A lost or
  doubled marker is refused here, naming the producer to fix.

The engraver's chord ANCHOR (`output.chord_group`) is always the lowest member: a notation fact (the stem, beam and
cursor carrier), not the line. Two readings are built from ONE grouping (`_groups`), so they can never disagree: the
LINE (`voice_lines`, what the line kinds read -- parallels, repeats, resolutions) and the rest of the SONORITY
(`voice_members`: line note onset -> the group's non-line members, marked or not, the physical pitches the sonority
kinds read beside the line).

Two readers need exactly the line reading and must never disagree about it: the piece checker, whose vertical checks
read the line (`checker.piece_checker_timeline._split_by_voice`), and the dissonance-artefact detector
(`theory.artefact_detect`), whose approach/departure geometry is a question about a LINE. The piece checker's two
PART kinds deliberately do NOT read it (the parts core's K9d, `checker.part_slices._top_line`): they read a part by
its TOP, the parts census's reading, so the checker and the census ruler measure fusion and collision alike; the
other line readers are unchanged. Read as successive notes, a chord member has its partner for a neighbour, so
adjacency fails and the tone is misnamed; and every member gets a label of its own, two labels at one instant in one
voice (finding #0378). It lives in `theory` because the detector sits below `checker` (A009) and may not import it.
"""

from itertools import groupby

from common.domain import Note


def _line_note(*, group: list[Note], voice: int) -> Note:
    """The line note of a co-onset group. An UNMARKED group (no grip tone) reads its lowest member, the reading every
    producer before G3d declares by placement (Device D, the struck support, the arioso octaves, the sequence stacks)
    and the corpus readers rely on. A MARKED group has exactly one unmarked member, which is its line: a lost or
    doubled marker is refused here, naming the producer to fix. All members share one duration (D008, as today).

    A one-note group returns that note unchanged, so a voice with no chords reads exactly as its notes. A co-onset
    group of UNEQUAL durations is a partial overlap -- the D008 renderer bug -- not a chord, and it stays loud."""
    dur: int = group[0].duration.ticks
    assert all(n.duration.ticks == dur for n in group), (
        f"voice {voice} has co-onset notes of unequal duration at onset {group[0].onset} -- that "
        f"is a partial overlap, not a chord; a voice is monophonic apart from an equal-duration "
        f"double-stop; fix the renderer (D008)"
    )
    if not any(n.grip for n in group):
        return min(group, key=lambda n: n.pitch)
    unmarked: list[Note] = [n for n in group if not n.grip]
    assert len(unmarked) == 1, (
        f"voice {voice} at onset {group[0].onset} strikes a grip {sorted(n.pitch for n in group)} with "
        f"{len(unmarked)} unmarked members -- a group with grip tones has exactly ONE unmarked member, its line "
        f"note; a grip marker was lost (a pass rebuilt the Note without `grip`) or doubled (the grip channel marked "
        f"its line note, or minted a second line note at that onset): fix that producer (G3d S1.2)"
    )
    return unmarked[0]


def _groups(*, notes: list[Note]) -> dict[int, list[list[Note]]]:
    """Per voice, its notes as CO-ONSET GROUPS in onset order, each group in pitch order: the ONE grouping both
    readings (`voice_lines`, `voice_members`) are built from, so the two can never disagree (L017, #0378)."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    return {
        voice: [list(group) for _, group in groupby(
            sorted(vnotes, key=lambda n: (n.onset.ticks, n.pitch)), key=lambda n: n.onset.ticks)]
        for voice, vnotes in by_voice.items()
    }


def _line(*, voice: int, groups: list[list[Note]]) -> list[Note]:
    """One voice's co-onset groups (onset order) as its line: each group collapsed to its line note, and every
    remaining overlap refused."""
    line_notes: list[Note] = [_line_note(group=group, voice=voice) for group in groups]
    for prev, nxt in zip(line_notes, line_notes[1:]):
        assert prev.onset.ticks + prev.duration.ticks <= nxt.onset.ticks, (
            f"overlapping notes in voice {voice} at onsets {prev.onset} and {nxt.onset} -- a "
            f"voice is monophonic apart from an equal-duration double-stop; fix the renderer (D008)"
        )
    return line_notes


def voice_lines(*, notes: list[Note]) -> dict[int, list[Note]]:
    """Per voice, its line: onset-sorted, each co-onset group collapsed to its line note (the line rule,
    `_line_note`), any other overlap refused.

    Every returned line is strictly monophonic (`onset + duration <= next onset`), so whatever is
    anchored one-per-note on it -- a checker's vertical, an artefact label -- cannot overlap
    within a voice. The caller's list and notes are not mutated."""
    return {voice: _line(voice=voice, groups=groups) for voice, groups in _groups(notes=notes).items()}


def voice_members(*, notes: list[Note]) -> dict[int, dict[int, tuple[Note, ...]]]:
    """voice -> line note onset tick -> the group's NON-line members in pitch order (marked or not: the physical
    sonority). Empty for a chordless voice.

    Built from the same grouping and the same line rule as `voice_lines`, so it refuses exactly what that refuses,
    and a voice's line note plus its members are every pitch the voice strikes at that onset. The caller's list and
    notes are not mutated."""
    out: dict[int, dict[int, tuple[Note, ...]]] = {}
    for voice, groups in _groups(notes=notes).items():
        line_notes: list[Note] = _line(voice=voice, groups=groups)
        out[voice] = {line_note.onset.ticks: tuple(n for n in group if n is not line_note)
                      for line_note, group in zip(line_notes, groups) if len(group) > 1}
    return out
