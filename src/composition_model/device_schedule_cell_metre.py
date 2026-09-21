"""Whether a mined figure cell may be drawn in a composing metre -- the METRE GATE (#0507).

Blind Bob, asked whether a 3/4 prelude phrases in its own metre: *"the twelve-semiquaver cell is
built in two mirrored halves of six ... that divides the bar 6+6 -- two dotted crotchets -- so the
ear hears a compound duple pulse, 6/8 twice over, while the barline insists on three crotchets.
Beat 2 receives no articulation of any kind in fourteen of the twenty-three bars."*

The mechanism was four lines, and the number was worse than 3/4. The draw admitted any cell whose
span DIVIDED the composing bar, and `source.metre` -- recorded on every pool row, asserted present
by the palette -- was never consulted. A 3/8 cell therefore tiled TWICE into a 3/4 bar and the
piece's real period became the cell's, not the metre's: the cell boundary falls at the half bar,
where a triple metre has no beat at all (`theory.metre.has_half_bar`). Counted over
`motion_preludes_cells.yaml`, 3/4 drew 6 of its 17 reachable cells from 3/8 and 2 from 6/8; **6/8
drew 15 of 17 from a metre they were not written in, and 9/8 six of seven.**

OPERATOR RULING 2026-09-21, choosing among the three routes the finding put up: **A REPEAT MUST FIT
THE BEATS** -- a short figure may repeat WITHIN a bar only where the repeat agrees with where that
bar's beats fall. Not same-metre-only (which drops 6/8 to two figures, 9/8 to one and 2/4 to one,
making those bar types effectively unusable) and not a re-mine (supply is a second question and must
not be used to avoid the rule). Two clauses carry it over the old tiling test, and each earns its
place:

1. **The statement's period must be commensurate with the DESTINATION's beat.** A 3/8 cell in 3/4
   has a period of three quavers against a crotchet beat -- neither divides the other, so its
   boundary lands off the beat and the bar regroups 6+6. A cell SHORTER than a beat is admitted:
   the beat is still articulated, every nth repetition.
2. **The two metres' BEATS must themselves be commensurate.** This catches a whole-bar cell, which
   has no tiling boundary to test: a 6/8 figure occupying a 3/4 bar is a hemiola in every bar, its
   dotted-crotchet beat against the destination's crotchet. 6/8 and 3/4 share a bar length and
   nothing else.

The ruling asked for "the beat GROUPING written down per bar type". It is already written down:
`theory.metre.beat_length` gives the NOTATED beat -- the dotted unit in a compound metre, the
denominator unit otherwise -- which is exactly the distinction this needs, and it is the one home
for it (L002). No second table states the same thing.

**A cell CAN be refused in the metre it was mined in, and that is the rule working, not a leak.**
Three rows across the pools are a half-bar statement in a TRIPLE bar -- `preludes` and
`corpus_wide` each carry a 3/4 cell of span 3/8, `corpus_wide` a 3/2 cell of span 3/4. Every one
tiles its own bar twice and lands its boundary at the half bar, which is Bob's 6+6 exactly; the
source metre does not excuse it, because the ruling is about where a REPEAT falls and not about
provenance. A `source_metre == metre` escape hatch would have re-admitted the very figure the
finding was raised about.

**What this gate is NOT, measured 2026-09-21 and recorded so it is not re-proposed.** It does not
screen where a cell's own interior LEAP falls. Over Bach's mined figures the salient gap (the note
after the widest interval) lands ON a pulse of the cell's OWN source metre in only 7 of
`motion_preludes`' 37 cells and 5 of `preludes`' 21. A gap screen -- or a gap-position preference,
which is the same claim wearing a ranking -- would therefore reject Bach's own figures in Bach's own
bars roughly four times in five. The residual 6+6 that survives this gate has a different producer,
named in #0507 and outside this module.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import GestureCell
from theory.metre import bar_length, beat_length

# A pool row as every consumer sees it: the metre the cell was MINED in, beside the cell. The
# source metre is half this module's gate and was loaded and dropped before, which is how a 3/8
# cell came to tile a 3/4 bar twice. The pair lives HERE, beside the only rule that needs it, so
# the cell loader, the metre palette, the currency ranking and the shape ranking can each name a
# row without importing one another (L002). Distinct from `analysis.device.extract_cell_vocab.
# MinedCell`, which is the MINE's row -- catalogue number, coverage, seat evidence -- not this.
SourcedCell = tuple[tuple[int, int], GestureCell]


def _commensurate(a: Fraction, b: Fraction) -> bool:
    """Does one of these durations divide the other? Neither may be zero."""
    assert a > 0 and b > 0, f"a duration must be positive, got {a} and {b}"
    return a % b == 0 or b % a == 0


def cell_span(cell: GestureCell) -> Fraction:
    """The statement's own total length in whole-note units -- its PERIOD when tiled."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"a cell's statement must have positive length, got {span}"
    return span


def tiles_the_bar(*, cell: GestureCell, bar: Fraction) -> bool:
    """The statement divides the composing bar, so tiling states it whole.

    The older half of the gate, kept verbatim in meaning. A statement that does not divide the bar
    cannot tile it: it would be truncated at every bar line, contradicting the metre. BWV 846 and
    846a were once excluded here (mined span 7/8) and the exclusion was blamed on this rule -- but
    the rule was right and its INPUT was wrong: the cell mine measured the statement from the first
    NOTE rather than the bar line, dropping the soprano's leading rest and emitting a 7/8 blob no
    metre can tile (#0311). Measured from the bar line the figure reduces to its true six-note
    half-bar statement (span 1/2), which tiles 4/4 twice and is admitted."""
    return cell_span(cell) <= bar and (bar / cell_span(cell)).denominator == 1


def cell_fits_metre(
    *, source_metre: tuple[int, int], cell: GestureCell, metre: tuple[int, int],
) -> bool:
    """May *cell*, mined in *source_metre*, be drawn in *metre*? The module docstring's two clauses
    laid over `tiles_the_bar`.

    A FILTER, not a preference -- the draw ORDER carries the preference (`_variety_first`, operator
    ruling 2026-08-19). A hard filter that can EMPTY a legal metre is a bug rather than a tuning,
    which is why the metre palette applies exactly this gate one level up: a metre is offered to a
    seed only where some cell survives here, so the draw that seed later makes cannot assert-empty.
    """
    if not tiles_the_bar(cell=cell, bar=bar_length(metre=metre)):
        return False
    beat: Fraction = beat_length(metre=metre)
    if not _commensurate(cell_span(cell), beat):
        return False
    return _commensurate(beat_length(metre=source_metre), beat)
