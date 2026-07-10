# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The top-level FormalPlan aggregate (see common.domain facade)."""

from dataclasses import dataclass, field
from fractions import Fraction
from common.domain_cadence import CadenceSpec, DramaturgicArc
from common.domain_harmony import HarmonicGrid
from common.domain_plan import (
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
)

@dataclass(frozen=True)
class FormalPlan:
    genre:              str
    voice_count:        int
    total_bars:         int
    bar_length:         Fraction
    entries:            list[EntrySpec]
    episodes:           list[EpisodeSpec]
    cadences:           list[CadenceSpec]
    arc:                DramaturgicArc
    harmonic_grid:      HarmonicGrid
    coverage_validated: bool  # True iff _validate_coverage has been run and passed
    # Figuration (prelude) sections. Empty for the imitative model; the
    # figuration model carries its body here and leaves entries/episodes
    # empty (docs/Tier3_Design/prelude_probe.md S4). Kept as a distinct
    # typed section list rather than overloading `episodes` because a
    # figuration span has no skeleton/transposition machinery -- the
    # branch-in-place precursor to the genre_pluralism R1 typed-sections
    # generalisation.
    figurations:        list[FigurationSpec] = field(default_factory=list)
    # The realised per-bar key journey [(start_bar, key), ...] the piece travels.
    # A figuration/tour genre (fortspinnung) composes its modulating journey inside
    # its own tower and leaves entries/episodes/cadences empty, so the tour is
    # recorded here for the annotation's Tonal channel to report -- without it the
    # key-area timeline sees only the home key (the tour is real in the grid but
    # unnamed). Empty for genres whose sections already carry their keys.
    key_areas:          tuple[tuple[int, str], ...] = ()
