"""The FORMATION: the ensemble class read as PLAYERS (docs/Tier3_Design/nvoice_parts.md S2.1-S2.2).

A formation names its PARTS (the engine's voices: part index = track), the BODY of each (the performer, L004:
equal ids are one player), each body's own constraints (its parts' order top to bottom, a ruled hand span, its
staves), which players share a home, and presence and veto bounds. It names no instrument (M011): a consort
binds each part to an instrument and actuator (`FormationBinding`, below). Frozen, hashable plain data (A009:
tuples, never dicts, so a binding can key a cache), loaded and checked by `common.formation_load`; the queries
below are the one statement of pair topology in the tree.

Read from K1 by the scoring (`driver_scoring.scoring_from_formation`): each part's body and band.
"""
from dataclasses import dataclass

from common.constants_formation import PAIR_DISTINCT, PAIR_SHARED, PART_FUNCTION_FOUNDATION
from common.constants_texture import OWNER_SELECTOR_FIRST_IN_ORDER, OWNER_SELECTOR_FOUNDATION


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
    staff_of: tuple[tuple[str, int], ...]   # (part, staff) pairs; empty = by order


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
    bodies: tuple[BodySpec, ...]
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

    def body(self, name: str) -> BodySpec:
        """The body *name* (a part's `body` id)."""
        found = [b for b in self.bodies if b.name == name]
        assert len(found) == 1, f"formation {self.name!r} has no body {name!r}; its bodies are {[b.name for b in self.bodies]}"
        return found[0]

    def pair_class(self, a: int, b: int) -> str:
        """`shared` when one player plays both parts (L004: their order holds), else `distinct`."""
        return PAIR_SHARED if self.parts[a].body == self.parts[b].body else PAIR_DISTINCT

    def order_pairs(self) -> tuple[tuple[int, int], ...]:
        """(upper, lower) index pairs of adjacent parts inside each body, from the body's declared order: the
        only source of an order row, a clearance row or a within-body crossing check."""
        return tuple((self.index(hi), self.index(lo)) for body in self.bodies
                     for hi, lo in zip(body.order, body.order[1:]))

    def shared_home_pairs(self) -> tuple[tuple[int, int], ...]:
        """Consecutive members of each home group, as index pairs: with the co-run pairs, the only pairs that
        carry the fusion and collision vetoes between players."""
        return tuple((self.index(a), self.index(b)) for group in self.home_groups
                     for a, b in zip(group.members, group.members[1:]))

    def foundation(self) -> int:
        """The one part whose function is the foundation (the loader guarantees exactly one)."""
        return next(i for i, p in enumerate(self.parts) if p.function == PART_FUNCTION_FOUNDATION)

    def first_in_order(self) -> int:
        """The first part of the formation's part order (`upper` at a keyboard): defined on the formation,
        never on a runner, so it is well-defined on a formation of many players (nvoice_parts.md S4.1)."""
        return 0

    def label_of(self, part: int) -> str:
        """The formation's word for *part* (its `label:`): what a trace prints for a part."""
        assert 0 <= part < len(self.parts), (
            f"formation {self.name!r} has parts 0..{len(self.parts) - 1}; there is no part {part}")
        return self.parts[part].label

    def select(self, selector: str) -> int:
        """The part an OWNER SELECTOR names (`constants_texture.OWNER_SELECTORS`)."""
        by_selector = {OWNER_SELECTOR_FIRST_IN_ORDER: self.first_in_order, OWNER_SELECTOR_FOUNDATION: self.foundation}
        assert selector in by_selector, (
            f"formation {self.name!r}: owner selector {selector!r} is not one of {sorted(by_selector)}")
        return by_selector[selector]()


@dataclass(frozen=True)
class PartBinding:
    """One consort row, planner-facing: the part it binds, the instrument stem (`data/instruments/<stem>.yaml`)
    and the actuators the part is seated on -- empty when the instrument has one actuator, one name for a held or
    seated hand (nvoice_parts.md S2.3). A list of two or more is a hand-free keyboard part (KB3); refused before."""
    part: str
    instrument: str
    actuators: tuple[str, ...]


@dataclass(frozen=True)
class FormationBinding:
    """The ONLY thing the planner receives from a consort (A005, render_mix spec S2.1): the formation and each
    part's row, row i = part i. The render-facing half is `mix.consort.ConsortMix`; no render field is here."""
    formation: Formation
    rows: tuple[PartBinding, ...]

    def __post_init__(self) -> None:
        parts = tuple(p.name for p in self.formation.parts)
        bound = tuple(r.part for r in self.rows)
        assert bound == parts, (
            f"formation {self.formation.name!r}: the rows bind {list(bound)}, but row i must bind part i of "
            f"{list(parts)}; reorder the rows or fix their `part:`")

    @property
    def instruments(self) -> tuple[str, ...]:
        """Each part's instrument stem, in part order (the compose-side instrument map)."""
        return tuple(r.instrument for r in self.rows)
