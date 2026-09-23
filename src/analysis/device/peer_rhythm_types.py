"""The plain rows the peer-rhythm mine reads and the records it emits.

Split from `extract_peer_rhythm` so the pure mine, its DB reader/emitter and these records are
three modules within the M008 size cap; the records live here because both of the other two
import them (the reader would otherwise import the mine only for its return type). See
`extract_peer_rhythm` for what the fields mean and `peer_rhythm_grammar.md` for the grammar.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class NoteRow:
    """One non-junk note as the miner reads it: actuator + bar + beat + offset."""
    actuator: int
    bar: int
    beat: float
    offset: Fraction


@dataclass(frozen=True)
class MovementDensity:
    """One movement's peer-density evidence: the drawn value plus its provenance."""
    catalog_number: str
    ordinal: int
    title: str
    metre: str                 # the movement's stated metre, or 'mixed' if it changes
    two_voice_bars: int
    density: float             # median over the movement's bars of peer:figure onset ratio
    equal_rate: float          # share of those bars carrying equal onset counts
    # The same ratio as a POSITION TRAJECTORY: its median within each of
    # `peer_density_curve.CURVE_BINS` equal position bins, in bar order, same units as `density`.
    # `density` is this curve's midpoint with the shape thrown away, and the shape is what a
    # density lift is made of -- a consumer drawing from the scalar alone can only build a
    # stationary peer.
    curve: tuple[float, ...]


@dataclass(frozen=True)
class MetreProfile:
    """One metre's pooled peer articulation: the attack rate of each bar-relative 16th slot."""
    metre: str                 # 'num/den'
    slots: int                 # bar length in 16ths (len(rates))
    bars: int                  # metre-stable two-voice bars pooled into the rates
    rates: tuple[float, ...]   # per-slot peer attack rate, in [0, 1]


@dataclass(frozen=True)
class PeerRhythm:
    """The whole artefact: the drawable density population + the shared metre profiles."""
    densities: tuple[MovementDensity, ...]
    profiles: tuple[MetreProfile, ...]
    total_two_voice_bars: int
    excluded: dict[str, int]           # density reason -> movement count
    profile_excluded: dict[str, int]   # metre 'num/den' -> bars dropped below the floor
    # The same profiles split by the FIGURE's currency (`peer_currency_profile`), each under the
    # same floor: currency -> its profiles, and currency -> metre -> bars dropped below it.
    currency_profiles: dict[str, tuple[MetreProfile, ...]]
    currency_profile_excluded: dict[str, dict[str, int]]
    single_onset_bars: int             # pooled bars whose figure struck once, so carry no currency
