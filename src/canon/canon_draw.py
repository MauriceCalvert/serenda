"""The canon-aware SUBJECT DRAW -- feasibility fixed at source (L021).

Not every subject admits a strict canon: the dux must sing the subject's motive
AND stay consonant with its own past, and some subjects leave no legal seat. That
is a property of the SUBJECT, so it is settled where the subject is drawn, not by
loosening the canon later. Each attempt draws a fresh subject (a seed stride, the
generator's own retry convention) and REHEARSES the whole canon over the ground;
the first subject that admits one is kept, and if the budget runs out the draw
refuses loudly and names the fix.

The rehearsal is the real thing, over the same ground grid and the same length the
render will use, so "it admitted a canon" means the piece composes -- not that a
prefix did. It reasons on the NOTIONAL band rather than the seated one (the scoring
is not resolved at draw time), which is sound because feasibility is octave-
invariant -- canon_band.notional_band, proved by check_band_octave_shift. If the two
ever disagreed the model's render_body would say so and stop, not paper over it.
"""

import dataclasses
from fractions import Fraction

from common.domain import (
    FigurationSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
)
from common.domain_canon import CanonLock
from subject_source import SubjectSource
from theory.metre import bar_length
from tracer import Tracer

from canon.canon_band import notional_band
from canon.canon_cells import Cell, bar_cells
from canon.canon_line import build_canon
from canon.canon_spans import canon_cycles, canon_grid

# How many subjects are tried before the draw gives up. Small on purpose: a
# distance/interval pair that needs more than a handful of tries is mis-designed,
# and grinding through subjects would hide that.
_DRAW_ATTEMPTS: int = 8
# Prime stride between attempt seeds, matching the subject generator's own retry
# convention, so successive attempts draw genuinely different subjects.
_DRAW_SEED_STRIDE: int = 100_003


def rehearse(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, lock: CanonLock,
    band: tuple[int, int], total_bars: int,
) -> list[Note] | None:
    """The canon this subject yields over the ground, or None if it admits none."""
    bl: Fraction = bar_length(metre=brief.metre)
    cycles: list[FigurationSpec] = canon_cycles(
        home_key=brief.home_key, total_bars=total_bars, ground=brief.ground_degrees,
    )
    grid: HarmonicGrid = canon_grid(
        key_journey=[(1, brief.home_key)], cycles=cycles,
        total_bars=total_bars, metre=brief.metre,
    )
    cells: tuple[Cell, ...] = bar_cells(
        degrees=pair.subject_degrees, durations=pair.subject_durations, bar_length=bl,
    )
    return build_canon(
        cells=cells, grid=grid, lock=lock, band=band, metre=brief.metre,
        bar_length=bl, total_bars=total_bars, seed=brief.seed,
    )


def draw_canon_pair(
    *, brief: ResolvedBrief, subject_source: SubjectSource, lock: CanonLock,
    total_bars: int, tracer: Tracer,
) -> GeneratedSubjectPair:
    """The first drawn subject that admits a strict canon; refuses after the budget."""
    band: tuple[int, int] = notional_band(lock=lock, home_key=brief.home_key)
    for attempt in range(_DRAW_ATTEMPTS):
        attempt_brief: ResolvedBrief = dataclasses.replace(
            brief, seed=brief.seed + attempt * _DRAW_SEED_STRIDE,
        )
        pair: GeneratedSubjectPair = subject_source.generate(brief=attempt_brief)
        if rehearse(
            brief=brief, pair=pair, lock=lock, band=band, total_bars=total_bars,
        ) is not None:
            tracer.trace_decision(
                f"L1 Canon: subject admitted at draw {attempt + 1}/{_DRAW_ATTEMPTS} "
                f"(distance {lock.distance_bars} bars, interval "
                f"{lock.interval_semitones} semitones)"
            )
            return pair
    assert False, (
        f"no subject admits a strict canon at {lock.distance_bars} bars' distance "
        f"and {lock.interval_semitones} semitones in {brief.home_key} after "
        f"{_DRAW_ATTEMPTS} draws. The canon needs room for a form departure and its answer. Fix "
        f"the co-design: shorten the distance (and the ground with it), widen the "
        f"dux band by choosing a consort with more shared register, or loosen the "
        f"motive tolerance in canon_seat -- and re-audition, because each of those "
        f"changes what a canon of this genre sounds like."
    )
