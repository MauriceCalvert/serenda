# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Note and low-level analysis primitives (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class Note:
    pitch:    int       # concert-pitch MIDI
    onset:    Fraction  # WHOLE-NOTE units from piece start; bar 1 beat 1 = Fraction(0)
    duration: Fraction  # WHOLE-NOTE units; must be > 0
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

