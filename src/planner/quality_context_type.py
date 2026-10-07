"""The QUALITY CONTEXT a piece draws its chord qualities with (S18, #0290), split out of
`planner.harmonic_planner_resolve` at the M008 gate; that module re-exports it.
"""

from dataclasses import dataclass
import random

from planner.quality_table import QualityTable


@dataclass(frozen=True)
class QualityContext:
    """What a piece needs to draw qualities: the mined table, its own drawn profile
    (S18 Q1a, stamped once per piece) and its RNG stream.

    Its PRESENCE is the adoption gate. A model that passes none takes the plain diatonic
    triad on every slot, exactly as before S18 -- which is what keeps this change confined
    to the figuration path while the mechanism stays single and central.

    `raised_sixth_rises` (toccata.md S6l.11, opt-in, default off so every other model is
    byte-identical): a minor key's chord that sounds its RAISED sixth (melodic minor's
    Dorian ii, melodic IV, sharp-vi-diminished) is drawn only right before a dominant, where
    that sixth rises to the leading tone (`planner.raised_sixth`).
    """

    table: QualityTable
    profile: dict[str, float]
    rng: random.Random
    raised_sixth_rises: bool = False
