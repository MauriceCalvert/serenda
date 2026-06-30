"""Rhythm plane for the melody core (stage 1).

The rhythm plane is decoupled from the tonal plane (the operator's two-plane
gesture method). Stage 1 reuses the gait renderer's strong-beat-attacking cell
machinery (A007): a primary and a contrasting secondary statement cell arranged
across the bars by the seed-drawn rhythm plan, the final bar the settled cadence
cell. Every cell attacks every strong beat, so the inherited bass's consonance
guarantee is untouched.

Coupling the cell choice to the head's rhythmic character is a stage-1 ear lever
inside this frozen interface (E001), not a structural change.
"""

from fractions import Fraction

from common.constants import GAIT_MELODY_CORE_COUNT_RANGE
from common.domain import FigurationSpec, GaitVariant
from figuration.gait_renderer import _phrase_rhythm


def rhythm_plane(
    *,
    span: FigurationSpec,
    variant: GaitVariant,
    metre: tuple[int, int],
    bl: Fraction,
) -> list[list[Fraction]]:
    """One rhythmic cell per bar of the span: the gait per-phrase rhythm
    (strong-beat-attacking statement cells, the last bar settled), reused (A007)
    but over the WIDER melody-core cell-count band and honouring the variant's
    seed-drawn ``density`` -- so two seeds differ sparse-vs-busy, a real rhythmic
    difference, while the proven strong-beat/bass-consonance guarantee holds."""
    return _phrase_rhythm(
        bar_length=bl, metre=metre, variant=variant, n_bars=span.bars,
        count_range=GAIT_MELODY_CORE_COUNT_RANGE,
    )
