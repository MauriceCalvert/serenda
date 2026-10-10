"""Voice-timeline primitives for the piece checker.

The low-level note/voice sampling every check group draws on: read each voice
as its line (delegated to `theory.voice_line`, the reading the artefact detector
shares -- L017, #0378), ask what a voice sounds at an instant, walk the common
offsets of a pair, and recognise a pedal point. Split out of piece_checker
(M008); re-exported from checker.piece_checker for external callers.

A check that visits many instants walks them ONCE (`_sounding_index_walk`,
`_pair_vertical_indices`) and hands the note's INDEX to its predicates
(`_is_pedal_index`), instead of rescanning the voice per instant with
`_note_sounding_at` / `_note_index_at` -- those rescans made the checker
O(n^2) in the notes it gates (finding #0376).

Every time here is a `Ticks` (a Note's onset and duration are), and the walks compare and add
the raw `.ticks` ints: the checker's innermost loop was 40% of a fugue4 compose on Fraction
arithmetic (2026-10-03), then on Fraction's numerator/denominator reads (the walk session's
profile, 2026-10-08); on ints it is the loop and nothing else.
"""

from fractions import Fraction

from common.domain import Note
from common.ticks import Ticks, of_ticks, time_ticks
from theory.voice_line import voice_lines


def _split_by_voice(notes: list[Note]) -> dict[int, list[Note]]:
    """Each voice as its LINE: sorted by onset, each co-onset group collapsed to its
    line note, every remaining overlap refused (D008).

    The reading itself is `theory.voice_line.voice_lines`, shared with the artefact
    detector so the two can never disagree about what a voice's line is (L017, #0378).
    A voice is monophonic EXCEPT for an equal-duration co-onset group (a chord struck by
    one part). THE LINE RULE (`theory.voice_line._line_note`): a group with no grip tone
    reads its LOWEST member -- the duetto's pseudo-third double, the struck support, the
    sequence stacks and the arioso octaves, whose added members are certified at their
    producing seats; a group with GRIP TONES (`Note.grip`, G3d) reads its one unmarked
    member. The other members are invisible to every check that reads this line -- the
    line note IS the real line -- and are read, where a check wants the physical
    sonority, through `theory.voice_line.voice_members` (lines vs sonority: the G3d
    design, docs/Tier3_Design/scarlatti_grips/design.md S4)."""
    return voice_lines(notes=notes)


def _note_sounding_at(
    vnotes: list[Note],
    position: Ticks | Fraction,
) -> Note | None:
    """The note of one voice sounding at *position*, or None (rest)."""
    t: int = time_ticks(position)
    for n in vnotes:
        if n.onset.ticks <= t < n.onset.ticks + n.duration.ticks:
            return n
        if n.onset.ticks > t:
            return None
    return None


def _note_index_at(
    vnotes: list[Note],
    position: Ticks | Fraction,
) -> int | None:
    """Index of the note sounding at *position*, or None."""
    t: int = time_ticks(position)
    for i, n in enumerate(vnotes):
        if n.onset.ticks <= t < n.onset.ticks + n.duration.ticks:
            return i
        if n.onset.ticks > t:
            return None
    return None


def _is_pedal_at(
    vnotes: list[Note],
    position: Ticks | Fraction,
    bl: Ticks | Fraction,
) -> bool:
    """True if the note sounding at *position* belongs to a pedal
    point: one pitch sounding continuously (held or re-struck without
    interruption) for at least one full bar (R015 as amended,
    v1_3_plan item 10)."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    return idx is not None and _is_pedal_index(vnotes=vnotes, idx=idx, bl=bl)


def _is_pedal_index(vnotes: list[Note], idx: int, bl: Ticks | Fraction) -> bool:
    """`_is_pedal_at` for the note at *idx* -- the caller's walk already knows which note sounds."""
    pitch: int = vnotes[idx].pitch
    start: int = idx
    while (
        start > 0
        and vnotes[start - 1].pitch == pitch
        and vnotes[start - 1].onset.ticks + vnotes[start - 1].duration.ticks
        == vnotes[start].onset.ticks
    ):
        start -= 1
    end: int = idx
    while (
        end + 1 < len(vnotes)
        and vnotes[end + 1].pitch == pitch
        and vnotes[end].onset.ticks + vnotes[end].duration.ticks == vnotes[end + 1].onset.ticks
    ):
        end += 1
    span: int = vnotes[end].onset.ticks + vnotes[end].duration.ticks - vnotes[start].onset.ticks
    return span >= time_ticks(bl)


def _sounding_index_walk(
    vnotes: list[Note],
    positions: list[Ticks] | list[Fraction],
) -> list[int | None]:
    """The index in *vnotes* of the note sounding at each of *positions*, or None per rest.

    *positions* MUST be sorted ascending and *vnotes* sorted by onset. One monotonic pointer
    serves every position, so the walk is O(len(vnotes) + len(positions)), not a rescan per
    position. At each position it yields exactly the index `_note_index_at` would: the pointer
    rests on the first note not yet ended at *t* (a note sounds at *t* iff
    `onset <= t < onset + duration`, so a note ending exactly at *t* is past), and on an
    onset-sorted list that is the first note that can contain *t* -- the one the scan finds.

    The comparisons are on raw tick ints: the pointer's note is read once, as it is reached, into
    its onset and end ticks (`_onset_end`), and each position once into its ticks (`time_ticks`, the
    seam for a position a not-yet-migrated producer still hands over as a Fraction)."""
    return _walk_ticks(vnotes, [time_ticks(position) for position in positions])


def _walk_ticks(vnotes: list[Note], ticks: list[int]) -> list[int | None]:
    """`_sounding_index_walk` with the positions already raw ticks (same preconditions): the core the
    applicator and the grid walks call directly, so a position is never boxed on the way in."""
    out: list[int | None] = []
    i: int = 0
    n: int = len(vnotes)
    on = end = 0
    if n:
        on, end = _onset_end(vnotes[0])
    for t in ticks:
        while i < n and end <= t:
            i += 1
            if i < n:
                on, end = _onset_end(vnotes[i])
        out.append(i if i < n and on <= t else None)
    return out


def _onset_end(note: Note) -> tuple[int, int]:
    """*note*'s onset and end (onset + duration) in raw ticks -- the ints `_sounding_index_walk` compares."""
    on: int = note.onset.ticks
    return on, on + note.duration.ticks


def _sounding_walk(
    vnotes: list[Note],
    positions: list[Ticks] | list[Fraction],
) -> list[Note | None]:
    """The note of *vnotes* sounding at each of *positions*, or None per rest: the note
    `_note_sounding_at` names at each, found by one `_sounding_index_walk` (same
    preconditions) instead of a rescan per position."""
    return [
        None if i is None else vnotes[i]
        for i in _sounding_index_walk(vnotes=vnotes, positions=positions)
    ]


def _pair_vertical_indices(
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[tuple[Ticks, int, int]]:
    """Every common offset of a voice pair, with the index of each voice's sounding note there.

    D013: the offsets are the attack onsets of either voice where both voices are sounding --
    when one voice sustains while the other attacks, they share an offset that is not an attack
    of the sustaining voice. Checking attacks alone misses these cases. The indices let a rule
    read a note's neighbours directly."""
    attacks: list[int] = sorted({n.onset.ticks for n in a_notes} | {n.onset.ticks for n in b_notes})
    a_at: list[int | None] = _walk_ticks(a_notes, attacks)
    b_at: list[int | None] = _walk_ticks(b_notes, attacks)
    return [
        (of_ticks(t), ia, ib) for t, ia, ib in zip(attacks, a_at, b_at)
        if ia is not None and ib is not None
    ]


def _pair_common_offsets(
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[Ticks]:
    """All attack onsets of either voice where both voices are sounding (D013; the
    offsets of `_pair_vertical_indices`, which also names the sounding notes)."""
    return [t for t, _ia, _ib in _pair_vertical_indices(a_notes=a_notes, b_notes=b_notes)]

