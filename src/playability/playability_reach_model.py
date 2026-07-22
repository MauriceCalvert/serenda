"""The actuator / instrument reach data model (voice_instrument_model.md
section 5): one actuator (a keyboard hand, a wind player's breath, a bow) and
the physical instrument that carries a set of them. The reach model the
vertical veto and the schema validator consume.
"""
from __future__ import annotations

from dataclasses import dataclass

from playability.playability_string_geometry import StringGeometry, multistop_reachable

VALID_REACH_METHODS: frozenset[str] = frozenset({"span", "monophonic", "strings"})


@dataclass(frozen=True)
class ActuatorReach:
    """One actuator (a keyboard hand, a wind player's breath, a bow) and
    the constraints on what it can sound at once."""
    name:             str
    lo:               int                  # sounding range low (concert MIDI)
    hi:               int                  # sounding range high
    method:           str                  # one of VALID_REACH_METHODS
    max_simultaneous: int                  # notes this actuator can hold at once
    max_leap:         int                  # PHYSICAL leap ceiling (semitones); see leap_veto
    span:             int | None           # semitones, method == "span"; else None
    geometry:         StringGeometry | None  # method == "strings"; else None
    # The harmonic-series pitch lock of a valveless natural brass (#0106): the
    # only pitches the lip can sound are the partials of the instrument's
    # fundamental. None for every chromatic instrument (the common case); a
    # frozenset of the playable concert-MIDI pitches when the YAML carries
    # `harmonics_fundamental`. See natural_harmonics / harmonic_veto.
    harmonics:        frozenset[int] | None = None

    def can_hold(self, pitches: tuple[int, ...]) -> bool:
        """Can this one actuator sound `pitches` together?"""
        if len(pitches) > self.max_simultaneous:
            return False
        if any(p < self.lo or p > self.hi for p in pitches):
            return False
        if self.harmonics is not None and any(p not in self.harmonics for p in pitches):
            # A natural (valveless) brass can sound only its harmonic series
            # (#0106) -- an in-range chromatic pitch off the series is unplayable.
            return False
        if self.method == "span":
            assert self.span is not None, (
                f"actuator {self.name!r}: span method needs a span "
                f"(schema validator should have caught this)"
            )
            if pitches and max(pitches) - min(pitches) > self.span:
                return False
        if self.method == "strings":
            assert self.geometry is not None, (
                f"actuator {self.name!r}: strings method needs geometry "
                f"(schema validator should have caught this)"
            )
            if not multistop_reachable(pitches=pitches, geometry=self.geometry):
                return False
        return True


@dataclass(frozen=True)
class InstrumentReach:
    """One physical instrument's actuators -- the reach model the veto and
    the schema validator consume."""
    name:      str
    actuators: tuple[ActuatorReach, ...]
