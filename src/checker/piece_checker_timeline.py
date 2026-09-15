"""Voice-timeline primitives for the piece checker.

The low-level note/voice sampling every check group draws on: group notes
by voice, ask what a voice sounds at an instant, walk the common offsets of
a pair, and recognise a pedal point. Split out of piece_checker (M008);
re-exported from checker.piece_checker for external callers.

A check that visits many instants walks them ONCE (`_sounding_index_walk`,
`_pair_vertical_indices`) and hands the note's INDEX to its predicates
(`_is_pedal_index`), instead of rescanning the voice per instant with
`_note_sounding_at` / `_note_index_at` -- those rescans made the checker
O(n^2) in the notes it gates (finding #0376).
"""

from fractions import Fraction

from common.domain import Note


def _chord_head(group: list[Note], voice: int) -> Note:
    """The melodic representative of a co-onset group: its lowest-pitch member,
    the same head convention the engraver uses (output.chord_group). A one-note
    group returns that note unchanged -- so a piece with no chords is byte-identical.

    A genuine chord (a double-stop -- the duetto's pseudo-third voice, bicinium_genre.md
    S3.3a) is co-onset AND equal-duration; the assert keeps a co-onset group with UNEQUAL
    durations loud, because that is a partial-overlap renderer bug (D008), not a chord. The
    added upper members are certified clean at the producing seat (episode.pseudo_third) and
    are deliberately invisible to the vertical checks here -- the head IS the real line."""
    dur: Fraction = group[0].duration
    assert all(n.duration == dur for n in group), (
        f"check_piece: voice {voice} has co-onset notes of unequal duration at "
        f"onset {group[0].onset} -- that is a partial overlap, not a chord; a voice "
        f"is monophonic apart from an equal-duration double-stop; fix the renderer (D008)"
    )
    return min(group, key=lambda n: n.pitch)


def _split_by_voice(notes: list[Note]) -> dict[int, list[Note]]:
    """Group notes by voice, sorted by onset; collapse each co-onset chord to its
    head; reject the remaining overlaps.

    A voice is monophonic EXCEPT for an equal-duration double-stop (a chord -- the
    duetto's pseudo-third voice). Co-onset equal-duration notes collapse to the melodic
    head (`_chord_head`); everything downstream then reads one line per voice exactly as
    before. Any residual overlap (distinct onsets, durations overlapping) is still the
    D008 renderer bug the assert names -- a chord is the ONE tolerated simultaneity."""
    grouped: dict[int, list[Note]] = {}
    for n in notes:
        grouped.setdefault(n.voice, []).append(n)
    by_voice: dict[int, list[Note]] = {}
    for voice, vnotes in grouped.items():
        vnotes.sort(key=lambda n: (n.onset, n.pitch))
        heads: list[Note] = []
        i: int = 0
        while i < len(vnotes):
            j: int = i
            while j < len(vnotes) and vnotes[j].onset == vnotes[i].onset:
                j += 1
            heads.append(_chord_head(group=vnotes[i:j], voice=voice))
            i = j
        for k in range(len(heads) - 1):
            assert heads[k].onset + heads[k].duration <= heads[k + 1].onset, (
                f"check_piece: overlapping notes in voice {voice} at onsets "
                f"{heads[k].onset} and {heads[k + 1].onset} -- a voice is "
                f"monophonic; fix the renderer (D008)"
            )
        by_voice[voice] = heads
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
    return idx is not None and _is_pedal_index(vnotes=vnotes, idx=idx, bl=bl)


def _is_pedal_index(vnotes: list[Note], idx: int, bl: Fraction) -> bool:
    """`_is_pedal_at` for the note at *idx* -- the caller's walk already knows which note sounds."""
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


def _sounding_index_walk(
    vnotes: list[Note],
    positions: list[Fraction],
) -> list[int | None]:
    """The index in *vnotes* of the note sounding at each of *positions*, or None per rest.

    *positions* MUST be sorted ascending and *vnotes* sorted by onset. One monotonic pointer
    serves every position, so the walk is O(len(vnotes) + len(positions)), not a rescan per
    position. At each position it yields exactly the index `_note_index_at` would: the pointer
    rests on the first note not yet ended at *t* (a note sounds at *t* iff
    `onset <= t < onset + duration`, so a note ending exactly at *t* is past), and on an
    onset-sorted list that is the first note that can contain *t* -- the one the scan finds."""
    out: list[int | None] = []
    i: int = 0
    n: int = len(vnotes)
    for t in positions:
        while i < n and vnotes[i].onset + vnotes[i].duration <= t:
            i += 1
        out.append(i if i < n and vnotes[i].onset <= t else None)
    return out


def _sounding_walk(
    vnotes: list[Note],
    positions: list[Fraction],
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
) -> list[tuple[Fraction, int, int]]:
    """Every common offset of a voice pair, with the index of each voice's sounding note there.

    D013: the offsets are the attack onsets of either voice where both voices are sounding --
    when one voice sustains while the other attacks, they share an offset that is not an attack
    of the sustaining voice. Checking attacks alone misses these cases. The indices let a rule
    read a note's neighbours directly."""
    attacks: list[Fraction] = sorted(
        {n.onset for n in a_notes} | {n.onset for n in b_notes}
    )
    a_at: list[int | None] = _sounding_index_walk(vnotes=a_notes, positions=attacks)
    b_at: list[int | None] = _sounding_index_walk(vnotes=b_notes, positions=attacks)
    return [
        (t, ia, ib) for t, ia, ib in zip(attacks, a_at, b_at)
        if ia is not None and ib is not None
    ]


def _pair_common_offsets(
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[Fraction]:
    """All attack onsets of either voice where both voices are sounding (D013; the
    offsets of `_pair_vertical_indices`, which also names the sounding notes)."""
    return [t for t, _ia, _ib in _pair_vertical_indices(a_notes=a_notes, b_notes=b_notes)]
