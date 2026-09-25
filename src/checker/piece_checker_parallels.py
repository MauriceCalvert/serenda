"""D013: parallel perfects at common offsets.

The realised-pitch parallel-perfect detector -- the SINGLE authority
(`find_pair_parallels`) the generators call at source and the checker walk
(`_check_parallel_perfects`) both consume. Split out of piece_checker (M008);
re-exported from checker.piece_checker.

This is the NOTE-TO-NOTE arm: it judges two consecutive common offsets, so a
passing note between two perfects breaks its pair, and it exempts contrary and
oblique motion. Its metric SIBLING, `checker.piece_checker_beat_octaves`, samples
the same voice pair on the metre's grids and holds two kinds this walk cannot
see: W4's `beat_octaves` (an octave/unison on two consecutive beats with any voice
moving between them) and the metric class's `metric_parallels` (this module's own
similar-perfect predicate, or contrary octaves, on two consecutive beats or
subdivisions with both pitch classes moved). The metric module READS
`is_parallel_perfect_pair` (the class's spine) and this walk's common offsets (to
drop what this kind already reports); this module reads nothing of it. All three
kinds sit side by side in one check_piece statement.
"""

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.domain import Note

from checker.piece_checker_applicator import (
    _verticals_for_pair,
    for_simultaneous_pairs,
)
from checker.piece_checker_faults import PieceFault, VerticalPair
from checker.piece_checker_render import midi


def is_parallel_perfect_pair(
    a1: int,
    b1: int,
    a2: int,
    b2: int,
) -> bool:
    """D013 pair predicate on two consecutive verticals: (a1, b1) ->
    (a2, b2) is parallel perfect motion iff both verticals share one
    perfect class (unison/octave or fifth) and both voices move in the
    same direction. Oblique motion (a repeated/sustained pitch) and
    contrary motion into a perfect (the hidden-motion class) are not
    D013 parallels. Single source of truth (L017) for the checker walk
    below and the render-time seam contract (#0008). Contrary or oblique
    octaves on two consecutive BEATS are the sibling predicate's
    (`piece_checker_beat_octaves.is_beat_octave_pair`), not this one's; the
    metric class (`is_metric_parallel_pair`) reads this predicate verbatim as
    its spine, on grid verticals rather than common offsets."""
    iv1: int = abs(a1 - b1) % 12
    iv2: int = abs(a2 - b2) % 12
    if iv1 not in PIECE_PERFECT_SEMITONE_CLASSES or iv2 != iv1:
        return False
    da: int = a2 - a1
    db: int = b2 - b1
    if da == 0 or db == 0:
        return False
    return (da > 0) == (db > 0)


def _pair_parallels_from_verticals(
    verticals: list[VerticalPair],
) -> list[PieceFault]:
    """D013 parallel-perfect rule over one pair's common-offset verticals:
    consecutive verticals in similar motion into the same perfect class.
    Shared by the checker applicator (`_check_parallel_perfects`) and the
    at-source authority (`find_pair_parallels`)."""
    faults: list[PieceFault] = []
    for prev, cur in zip(verticals, verticals[1:]):
        if not is_parallel_perfect_pair(
            a1=prev.na.pitch, b1=prev.nb.pitch,
            a2=cur.na.pitch, b2=cur.nb.pitch,
        ):
            continue
        name: str = (
            "octaves/unisons" if abs(prev.na.pitch - prev.nb.pitch) % 12 == 0  # lawcheck: L028 a pitch-class identity
            else "fifths"
        )
        # No onsets: the fault stamps its own (cur.t), and the vertical it moved FROM
        # is by definition the preceding common offset -- naming it in raw whole-note
        # units said nothing the pitches do not (piece_checker_render).
        faults.append(PieceFault(
            kind="parallel_perfect",
            onset=cur.t,
            voices=(cur.va, cur.vb),
            detail=(
                f"parallel {name}: "
                f"{midi(prev.na.pitch, prev.nb.pitch)} -> "
                f"{midi(cur.na.pitch, cur.nb.pitch)}"
            ),
        ))
    return faults


def find_pair_parallels(
    a_notes: list[Note],
    b_notes: list[Note],
    va: int = 0,
    vb: int = 1,
) -> list[PieceFault]:
    """Realised-pitch D013 detector over a two-voice note list -- the
    SINGLE authority shared with check_piece (D010 "guards detect,
    generators prevent"; D008 "no downstream fixes"). The generators
    call this AT SOURCE to reject a pitch choice that parallels in the
    realised surface before it reaches the piece checker, instead of
    relying on their internal attack-sampled, degree-collapsed (%7)
    approximation, which misses common offsets where one voice attacks
    while the other sustains (the #0023/#0028 leak class).

    Each list is one monophonic voice (any onset order); returns the
    parallel-perfect faults between them, identical to what check_piece
    reports for the same pair. Chromatic spelling is the checker's final
    authority: callers that pass natural-scale MIDI accept the #0008 seam
    convention that the checker remains the last word on the spelled
    surface. The grid-sampled siblings, `find_pair_beat_octaves` (W4's
    `beat_octaves`) and `find_pair_metric_parallels` (the metric class), are
    the same kind of single authority for their classes (they need the
    metre; this does not)."""
    a_sorted: list[Note] = sorted(a_notes, key=lambda n: n.onset)
    b_sorted: list[Note] = sorted(b_notes, key=lambda n: n.onset)
    return _check_pair_parallels(va=va, vb=vb, a_notes=a_sorted, b_notes=b_sorted)


def _check_parallel_perfects(
    by_voice: dict[int, list[Note]],
) -> list[PieceFault]:
    return for_simultaneous_pairs(
        by_voice=by_voice, rule=_pair_parallels_from_verticals,
    )


def _check_pair_parallels(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[PieceFault]:
    return _pair_parallels_from_verticals(_verticals_for_pair(
        va=va, vb=vb, a_notes=a_notes, b_notes=b_notes,
    ))
