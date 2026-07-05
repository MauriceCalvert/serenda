"""Voice-timeline primitives for the piece checker.

The low-level note/voice sampling every check group draws on: group notes
by voice, ask what a voice sounds at an instant, walk the common offsets of
a pair, and recognise a pedal point. Split out of piece_checker (M008);
re-exported from checker.piece_checker for external callers.
"""

from fractions import Fraction

from common.domain import Note


def _split_by_voice(notes: list[Note]) -> dict[int, list[Note]]:
    """Group notes by voice, sorted by onset; reject overlapping notes."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice, vnotes in by_voice.items():
        vnotes.sort(key=lambda n: n.onset)
        for i in range(len(vnotes) - 1):
            assert vnotes[i].onset + vnotes[i].duration <= vnotes[i + 1].onset, (
                f"check_piece: overlapping notes in voice {voice} at onsets "
                f"{vnotes[i].onset} and {vnotes[i + 1].onset} -- a voice is "
                f"monophonic; fix the renderer (D008)"
            )
    return by_voice


def _note_sounding_at(
    vnotes: list[Note],
    position: Fraction,
) -> Note | None:
    """The note of one voice sounding at *position*, or None (rest)."""
    for n in vnotes:
        if n.onset <= position < n.onset + n.duration:
            return n
        if n.onset > position:
            return None
    return None


def _note_index_at(
    vnotes: list[Note],
    position: Fraction,
) -> int | None:
    """Index of the note sounding at *position*, or None."""
    for i, n in enumerate(vnotes):
        if n.onset <= position < n.onset + n.duration:
            return i
        if n.onset > position:
            return None
    return None


def _is_pedal_at(
    vnotes: list[Note],
    position: Fraction,
    bl: Fraction,
) -> bool:
    """True if the note sounding at *position* belongs to a pedal
    point: one pitch sounding continuously (held or re-struck without
    interruption) for at least one full bar (R015 as amended,
    v1_3_plan item 10)."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    pitch: int = vnotes[idx].pitch
    start: int = idx
    while (
        start > 0
        and vnotes[start - 1].pitch == pitch
        and vnotes[start - 1].onset + vnotes[start - 1].duration
        == vnotes[start].onset
    ):
        start -= 1
    end: int = idx
    while (
        end + 1 < len(vnotes)
        and vnotes[end + 1].pitch == pitch
        and vnotes[end].onset + vnotes[end].duration == vnotes[end + 1].onset
    ):
        end += 1
    span: Fraction = (
        vnotes[end].onset + vnotes[end].duration - vnotes[start].onset
    )
    return span >= bl


def _sounding_walk(
    vnotes: list[Note],
    positions: list[Fraction],
) -> list[Note | None]:
    """The note of *vnotes* sounding at each of *positions*, or None per rest.

    *positions* MUST be sorted ascending and *vnotes* sorted by onset and
    non-overlapping (the monophonic-voice invariant `_split_by_voice`
    asserts). One monotonic pointer then replaces `_note_sounding_at`'s
    per-position linear scan, so a common-offset walk over n attacks is O(n),
    not O(n2). Byte-identical: at each position it yields exactly the note (or
    None) `_note_sounding_at` would -- a note sounds at *t* iff
    `onset <= t < onset + duration`, so a note ending exactly at *t* is past."""
    out: list[Note | None] = []
    i: int = 0
    n: int = len(vnotes)
    for t in positions:
        while i < n and vnotes[i].onset + vnotes[i].duration <= t:
            i += 1
        out.append(vnotes[i] if i < n and vnotes[i].onset <= t else None)
    return out


def _pair_common_offsets(
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[Fraction]:
    """All attack onsets of either voice where both voices are sounding.

    D013: parallels are checked at common offsets -- when one voice
    sustains while the other attacks, they share an offset that is not
    an attack of the sustaining voice. Checking attacks alone misses
    these cases.
    """
    attacks: list[Fraction] = sorted(
        {n.onset for n in a_notes} | {n.onset for n in b_notes}
    )
    a_sound: list[Note | None] = _sounding_walk(vnotes=a_notes, positions=attacks)
    b_sound: list[Note | None] = _sounding_walk(vnotes=b_notes, positions=attacks)
    return [
        t for t, na, nb in zip(attacks, a_sound, b_sound)
        if na is not None and nb is not None
    ]
