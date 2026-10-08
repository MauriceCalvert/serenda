# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Ticks(1, 4) = Fraction(1, 4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Note and low-level analysis primitives (see common.domain facade).

A Note's `onset` and `duration` are `common.ticks.Ticks` (whole-note units on the 3840-tick grid,
bit-identical to the Fraction they replace; `docs/Tier3_Design/ticks_duration.md`), so the hot
walks over notes compare and add raw `.ticks` ints. Until every producer builds its Notes from
Ticks, `__post_init__` is the migration SEAM: a Fraction (or any Rational) handed to either field is
converted on the grid once, at construction, and an off-grid value is refused there. The other
dataclasses below still read Fraction; they are converted as the modules producing them are.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.ticks import Ticks

@dataclass(frozen=True)
class Note:
    pitch:    int       # concert-pitch MIDI
    onset:    Ticks     # WHOLE-NOTE units from piece start; bar 1 beat 1 = Ticks(0)
    duration: Ticks     # WHOLE-NOTE units; must be > 0
    voice:    int       # 0-based
    degree:   int       # 1-based diatonic degree in the local key
    # The local KEY the degree is expressed in -- the exact key the emitter fed to the
    # L025 pitch computation that minted this note's (pitch, degree). The speller reads
    # it to fix the letter, so it NEVER re-derives the key from a separate structure that
    # could drift (finding 0179; L017 single source of truth). None only for notes off
    # the engraving path (analysis/mining); asserted present at the speller.
    local_key: str | None = None
    # Composed ornament SIGN (VALID_ORNAMENTS) or None. Planner-owned
    # (operator ruling 2026-07-03): the writers engrave it, never invent it;
    # the .note/.mid writers ignore it (a sign is realised by the player).
    ornament: str | None = None

    def __post_init__(self) -> None:
        # The migration seam (module docstring): a Ticks passes untouched, anything else lands
        # on the grid or is refused. `replace()` re-runs this and pays the two type checks only.
        if type(self.onset) is not Ticks:
            object.__setattr__(self, "onset", Ticks(self.onset))
        if type(self.duration) is not Ticks:
            object.__setattr__(self, "duration", Ticks(self.duration))

@dataclass(frozen=True)
class VoiceEvent:
    onset:  Fraction
    end:    Fraction
    degree: int
    midi:   int

@dataclass(frozen=True)
class IntervalPoint:
    onset:       Fraction
    interval_st: int
    dir_a:       int
    dir_b:       int

@dataclass(frozen=True)
class ParallelFault:
    onset_from:     Fraction
    onset_to:       Fraction
    interval_st:    int
    treatment:      str
    key:            str
    stretto_offset: Fraction | None

