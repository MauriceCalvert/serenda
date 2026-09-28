"""The FORMATION: the ensemble class read as PLAYERS (docs/Tier3_Design/nvoice_parts.md S2.1-S2.2).

A formation names its PARTS (the engine's voices: part index = track), the BODY of each (the performer, L004:
equal ids are one player), each body's own constraints (its parts' order top to bottom, a ruled hand span, its
staves), which players share a home, and presence and veto bounds. It names no instrument (M011): a consort
binds each part to an instrument and actuator. Frozen plain data (A009), loaded and checked by
`common.formation_load`; the queries below are the one statement of pair topology in the tree.

Dark at K0 (nvoice_parts_build.md): nothing in the engine reads a formation yet.
"""
from dataclasses import dataclass
from typing import Mapping

from common.constants_formation import PAIR_DISTINCT, PAIR_SHARED, PART_FUNCTION_FOUNDATION


@dataclass(frozen=True)
class HomeSource:
    """Where a part's home comes from: an artefact row (a whole frame), a mined spread, an authored position
    bound, or the planning band's centre; `half_width` is the home window's for the centre-only kinds."""
    kind: str
    row: str = ""
    artefact: str = ""
    position: tuple[float, float] | None = None
    half_width: int | None = None


@dataclass(frozen=True)
class GapSource:
    """A home group's coupling: the largest |home(next) - home(previous)|, mined (its p90) or authored."""
    kind: str
    artefact: str = ""
    semitones: int | None = None


@dataclass(frozen=True)
class PartSpec:
    name: str
    body: str
    function: str
    band: str
    home: HomeSource
    label: str


@dataclass(frozen=True)
class BodySpec:
    name: str
    order: tuple[str, ...]
    hand_span: int | None
    staves: str
    staff_of: Mapping[str, int]


@dataclass(frozen=True)
class HomeGroup:
    members: tuple[str, ...]
    max_gap: GapSource


@dataclass(frozen=True)
class PresenceSpec:
    tacet_causes: tuple[str, ...]
    silent_bar_share: tuple[float, float] | None


@dataclass(frozen=True)
class Formation:
    name: str
    parts: tuple[PartSpec, ...]
    bodies: Mapping[str, BodySpec]
    home_groups: tuple[HomeGroup, ...]
    eligible: tuple[str, ...]
    presence: PresenceSpec
    fusion_max_bars: int
    collision_max_beats: int

    def index(self, part: str) -> int:
        """The part's index (= its track, = the engine's voice)."""
        names = [p.name for p in self.parts]
        assert part in names, f"formation {self.name!r} has no part {part!r}; its parts are {names}"
        return names.index(part)

    def pair_class(self, a: int, b: int) -> str:
        """`shared` when one player plays both parts (L004: their order holds), else `distinct`."""
        return PAIR_SHARED if self.parts[a].body == self.parts[b].body else PAIR_DISTINCT

    def order_pairs(self) -> tuple[tuple[int, int], ...]:
        """(upper, lower) index pairs of adjacent parts inside each body, from the body's declared order: the
        only source of an order row, a clearance row or a within-body crossing check."""
        return tuple((self.index(hi), self.index(lo)) for body in self.bodies.values()
                     for hi, lo in zip(body.order, body.order[1:]))

    def shared_home_pairs(self) -> tuple[tuple[int, int], ...]:
        """Consecutive members of each home group, as index pairs: with the co-run pairs, the only pairs that
        carry the fusion and collision vetoes between players."""
        return tuple((self.index(a), self.index(b)) for group in self.home_groups
                     for a, b in zip(group.members, group.members[1:]))

    def foundation(self) -> int:
        """The one part whose function is the foundation (the loader guarantees exactly one)."""
        return next(i for i, p in enumerate(self.parts) if p.function == PART_FUNCTION_FOUNDATION)
