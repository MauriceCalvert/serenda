# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The march FOLLOWS THE PLAN (woven episodes, 2026-10-03; design output/episodes/design_episode_types.md).

The weave fills every gap between blocks with marches of a certified cell pair, each copy one half bar on. Until now
a copy's level was `direction * c`, the direction the half bar's parity -- one diatonic step per half bar, flipping by
the clock, whatever harmony the plan had drawn for that episode (`EpisodeSpec.harmonic_progression`, the grid's slots,
whose raises the weave then sounds). On a plan whose episodes are SEQUENCES (`FormalPlan.march_follows_plan`: a genre
naming `episode_sequences`, `planner.episode_sequence_draw`), a march chunk lying inside a sequenced episode instead
takes its copy levels from the PLANNED roots: each copy's root (the grid slot at its onset, read as a degree of its
own local key), stepped from the copy before by the folded diatonic step -- the step or its octave complement,
whichever leaves the running level nearer 0, as `common.episode_transposition.sequence_offset` folds a sequence's line
-- so a falling-fifths plan marches 0, 3, -1, 2 ... and a stepwise one 0, -1, -2 ... The grid and the march are then one
walker; the parity table stays the ranked backstop (`weaver_episode.march_candidates`).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import EpisodeSpec, HarmonicGrid
from theory.grid_harmony import degree_of_pc, slot_at
from weave.weave_complex import WeaveComplex

_DEGREES: int = 7


def march_windows(*, episodes: Sequence[EpisodeSpec], bar: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    """The whole-note windows of the plan's SEQUENCED episodes (a drawn `sequence_step`): the spans a march follows."""
    return tuple(((e.start_bar - 1) * bar + e.start_offset, (e.start_bar - 1 + e.bars) * bar)
                 for e in episodes if e.sequence_step is not None)


def planned_levels(*, cx: WeaveComplex, grid: HarmonicGrid | None, onset: Fraction,
                   copies: int) -> tuple[int, ...] | None:
    """The copy levels of a march chunk of *copies* half bars from *onset* that lies wholly inside one of the plan's
    sequenced episodes (`WeaveComplex.march_spans`), from the planned roots (module docstring); None for a chunk
    outside them (the parity march), or with no grid."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    end: Fraction = onset + copies * half
    if grid is None or not any(lo <= onset and end <= hi for lo, hi in cx.march_spans):
        return None
    degrees: list[int] = []
    for c in range(copies):
        slot = slot_at(grid, onset + c * half)
        degrees.append(degree_of_pc(pc=slot.root_pc, key=slot.local_key))
    levels: list[int] = [0]
    for before, now in zip(degrees, degrees[1:]):
        step: int = (now - before) % _DEGREES          # lawcheck: L028 a degree step on the seven-degree circle
        levels.append(min((levels[-1] + step, levels[-1] + step - _DEGREES), key=abs))
    return tuple(levels)
