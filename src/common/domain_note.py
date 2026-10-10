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
    # (operator ruling 2026-07-03): the writers engrave it, never invent it.
    # The .note writer and the checker keep the SIGN; the .mid and the humanise
    # sidecar SOUND it (output.ornament_realise, render-time).
    ornament: str | None = None
    # A GRIP TONE: struck WITH its part's line note -- same voice, same onset, same duration (lockstep, G3d) -- and
    # never a step of the line. A co-onset group with any grip tone has exactly one unmarked member, its LINE NOTE
    # (theory.voice_line). Minted only by the emission tail's grip channel; vocabulary.md S5 "grip".
    grip: bool = False

    def __post_init__(self) -> None:
        # The migration seam (module docstring): a Ticks passes untouched, anything else lands
        # on the grid or is refused. `replace()` re-runs this and pays the two type checks and
        # the grip assert only.
        if type(self.onset) is not Ticks:
            object.__setattr__(self, "onset", Ticks(self.onset))
        if type(self.duration) is not Ticks:
            object.__setattr__(self, "duration", Ticks(self.duration))
        assert not (self.grip and self.ornament is not None), (
            f"a grip tone (pitch {self.pitch}, voice {self.voice}, onset {self.onset}) carries the ornament sign "
            f"{self.ornament!r}: a grip tone is struck and released with its line note and carries no sign (G3d "
            f"S1.1) -- the grip channel must mint it unsigned, and never grip an ornamented note (S7.5)"
        )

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

