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
"""

from fractions import Fraction

from common.domain import Note
from theory.voice_line import voice_lines


def _split_by_voice(notes: list[Note]) -> dict[int, list[Note]]:
    """Each voice as its LINE: sorted by onset, each co-onset chord collapsed to its
    head, every remaining overlap refused (D008).

    The reading itself is `theory.voice_line.voice_lines`, shared with the artefact
    detector so the two can never disagree about what a voice's line is (L017, #0378).
    A voice is monophonic EXCEPT for an equal-duration double-stop (a chord -- the
    duetto's pseudo-third voice); its head is the lowest member, and the added upper
    members are certified clean at the producing seat (episode.pseudo_third) and are
    deliberately invisible to the vertical checks here -- the head IS the real line."""
    return voice_lines(notes=notes)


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
    onset-sorted list that is the first note that can contain *t* -- the one the scan finds.

    The comparisons are EXACT integer cross-products of the rationals' (numerator, denominator)
    pairs, every denominator positive (a <= b iff a.num * b.den <= b.num * a.den), and the pointer's
    note is read once, as it is reached, into its onset and end pairs: the same answers as Fraction
    arithmetic, without its per-operation normalisation and ABC dispatch -- the walk is the
    checker's innermost loop (40% of a fugue4 compose, 2026-10-03)."""
    out: list[int | None] = []
    i: int = 0
    n: int = len(vnotes)
    on_n = on_d = end_n = end_d = 0
    if n:
        on_n, on_d, end_n, end_d = _onset_end(vnotes[0])
    for t in positions:
        tn, td = t.numerator, t.denominator
        while i < n and end_n * td <= tn * end_d:
            i += 1
            if i < n:
                on_n, on_d, end_n, end_d = _onset_end(vnotes[i])
        out.append(i if i < n and on_n * td <= tn * on_d else None)
    return out


def _onset_end(note: Note) -> tuple[int, int, int, int]:
    """*note*'s onset and end (onset + duration) as unreduced (numerator, denominator) pairs, denominators
    positive -- the exact integer form `_sounding_index_walk` compares by cross-multiplication."""
    on, du = note.onset, note.duration
    return (on.numerator, on.denominator, on.numerator * du.denominator + du.numerator * on.denominator,
            on.denominator * du.denominator)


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
