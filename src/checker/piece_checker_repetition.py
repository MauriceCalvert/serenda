"""Literal-repeat HARD check for the piece checker (operator ruling 2026-07-11).

The same set of notes (>= 2 distinct pitches -- a single held pitch / pedal is exempt)
played IDENTICALLY 3+ times in a row is a hard fault, not merely a repetition-gate
warning. This reuses the loop scanner (checker.repetition in ``hard`` mode) and maps its
per-voice loops onto error-kind PieceFaults. A broken-chord prelude over CHANGING harmony
is spared automatically: its pitches change bar to bar, so it is never a LITERAL loop --
only a literally identical repeat bites (repetition.py study, 250 real Bach pieces).

An UNACCOMPANIED BOWED line alone (`piece_checker_repeat_runs.bowed_solo`) is judged with
P1 (`checker.repetition_pedal`, D019): its bariolage over an open-string pedal -- BWV 1006/1
bars 16-28, 1007/1 bars 31-33 -- is a figure, not a loop. Every other texture is judged
without it.
"""

from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_repeat_runs import bowed_solo
from checker.repetition import find_loops
from checker.repetition_invariant import (
    _MELODY_ONLY,
    BarShape,
    contour_of,
    repetition_faults,
)
from common.domain import Note
from theory.metre import bar_length


def _check_literal_repeats(
    *,
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    open_strings: dict[int, frozenset[int]] | None,
) -> list[PieceFault]:
    """One `literal_repeat` error per voice run that repeats an identical (pitch,
    duration) cell >= 3 times (hard mode); empty when the surface never literally
    triples. `open_strings` is `check_piece`'s: P1 reads the bowed solo's alone, and
    None (every keyboard caller) exempts nothing."""
    bl: Fraction = bar_length(metre=metre)
    solo: int | None = bowed_solo(by_voice=by_voice, open_strings=open_strings)
    exempting: dict[int, frozenset[int]] | None = (
        None if solo is None or open_strings is None else {solo: open_strings[solo]})
    return [
        PieceFault(
            kind="literal_repeat",
            onset=(warning.start_bar - 1) * bl,
            voices=(warning.voice,),
            detail=warning.detail,
        )
        for warning in find_loops(by_voice=by_voice, metre=metre, hard=True,
                                  open_strings=exempting)
    ]


def _check_repetition_invariant(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    """One `bar_shape_repeat` WARNING per run of the LEAD voice whose interval CONTOUR
    stays identical (under transposition) for more than two bars (operator ruling
    2026-08-14: a shape may repeat once transposed, but the third bar must change). Non-
    gating: it names melodic monotony, it never stops a compose or changes a note.

    Scoped by the Bach-prelude calibration (2026-08-14):
      - LEAD voice only (highest mean pitch). Accompaniment / inner voices legitimately
        repeat a fixed arpeggio shape (BWV 846's lower voices run 32 bars) -- idiomatic,
        not a fault.
      - CONTOUR (melody) axis only. The RHYTHM axis is corpus-refuted for this idiom: a
        uniform rhythm under a moving contour is the DEFINING figuration-prelude technique
        (BWV 846's lead holds one rhythm for 32 bars; 62% of prelude leads break a rhythm
        bound). It is excluded here and left for analysis / a deliberate supra-Bach choice.

    Distinct from `literal_repeat` (whole-texture, byte-identical, hard): this bounds the
    lead's melodic shape under transposition -- the running-figure contour monotony a
    literal check is spared from (a transposed cell is not a literal loop)."""
    if not by_voice:
        return []
    bl: Fraction = bar_length(metre=metre)
    lead: int = max(
        by_voice,
        key=lambda v: sum(n.pitch for n in by_voice[v]) / len(by_voice[v]),
    )
    by_bar: dict[int, list[Note]] = {}
    for n in by_voice[lead]:                   # already onset-sorted by _split_by_voice
        by_bar.setdefault(int(n.onset / bl) + 1, []).append(n)
    shapes: dict[int, list[BarShape]] = {lead: [
        BarShape(
            bar=bar,
            contour=contour_of(tuple(n.pitch for n in bar_notes)),
            rhythm=tuple(n.duration for n in bar_notes),
        )
        for bar, bar_notes in sorted(by_bar.items())
    ]}
    return [
        PieceFault(
            kind="bar_shape_repeat",
            onset=(rf.start_bar - 1) * bl,
            voices=(rf.voice,),
            detail=(
                f"lead voice {rf.voice} contour unchanged for {rf.run} bars from bar "
                f"{rf.start_bar} -- a shape may repeat once transposed, but the third bar "
                f"must change (rhythm may stay uniform -- idiomatic)"
            ),
        )
        for rf in repetition_faults(shapes, axes=_MELODY_ONLY)
    ]
