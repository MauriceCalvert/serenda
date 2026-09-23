# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""A FORM ARCHETYPE: one whole shape a prelude can be, not a set of bands (see common.domain).

Operator ruling 2026-09-20, after the band approach produced a piece worse than the simple thing
before it: *"the genre has N coherent form-archetypes, draw one and realise it"*. N is two, and
`cello_prelude_rules_layer.md` S9 is the measurement.

WHY A SHAPE AND NOT A DISTRIBUTION. Six preludes are not a sample from a population; they are six
decisions. Averaging them gave a `bars_per_phase` band of [5.25, 8.8] over a quantity that is bimodal
with nothing in its interior -- so the generator drew from a void, and more than half its draws were
rejected by its own other statistics. An archetype is coherent because it was a real shape, not
because its marginals happen to agree.

WHY THIS IS NOT R4 AGAIN. R4 gave each composition one named Bach FILE and read it entire, including
every table that decided its notes. An archetype carries the form and nothing else -- no per-piece
surface table -- and it names no piece. The purity concern and the coherence concern are different,
and dissolving the pieces into marginals answered the first by destroying the second.
"""
from dataclasses import dataclass

# The interior phase KINDS. A phase named for a degree in the mine (`spin_in_iii`) reduces to the
# kind a generator can honour whatever itinerary it drew.
SEQUENCE: str = "sequence"
TRAVEL_SPIN: str = "travel_spin"
HOME_SPIN: str = "home_spin"
PEDAL: str = "pedal"
INTERIOR_KINDS: tuple[str, ...] = (SEQUENCE, TRAVEL_SPIN, HOME_SPIN, PEDAL)
OPENING: str = "opening"
CLOSE: str = "close"
# The degrees a PEDAL BLOCK stands on. The family names every block for its degree and the two a
# generator can always honour are the tonic and the dominant of the key the block sits in; S9.4's
# fourth rule is that WHICH of them the closing block takes belongs to the archetype.
TONIC_DEGREE: str = "I"
DOMINANT_DEGREE: str = "V"
PEDAL_DEGREES: tuple[str, ...] = (TONIC_DEGREE, DOMINANT_DEGREE)


@dataclass(frozen=True)
class Archetype:
    """One coherent form: how many phases, how long each runs, and what fills the interior.

    `interior` and the three length pools are `(value, count)` pairs rather than mappings so the
    record stays frozen and hashable. `sequences` is an EXACT count, not a share: BWV 1009 writes
    four among eight interior phases and BWV 1010 four among seven, so it does not scale."""
    name:            str
    attested_by:     int
    phase_count:     tuple[int, int]
    phase_bars:      tuple[float, float]
    sequences:       int
    closes_over:     str
    interior:        tuple[tuple[str, int], ...]
    opening_lengths: tuple[tuple[int, int], ...]
    interior_lengths: tuple[tuple[int, int], ...]
    close_lengths:   tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        assert self.phase_count[0] >= 3, (
            f"{self.name}: a form with {self.phase_count[0]} phases has no interior between its "
            f"opening and its close")
        assert self.phase_count[0] <= self.phase_count[1], f"{self.name}: {self.phase_count}"
        assert self.sequences <= self.phase_count[0] - 2, (
            f"{self.name}: {self.sequences} sequences cannot fit the {self.phase_count[0] - 2} "
            f"interior phases of its shortest form")
        assert {kind for kind, _count in self.interior} <= set(INTERIOR_KINDS), (
            f"{self.name}: interior {self.interior} is outside {INTERIOR_KINDS}")
        assert self.closes_over in PEDAL_DEGREES, (
            f"{self.name}: its close stands on {self.closes_over!r}, which is not a pedal degree "
            f"among {PEDAL_DEGREES}")
        for where, pool in (("opening", self.opening_lengths), ("interior", self.interior_lengths),
                            ("close", self.close_lengths)):
            assert pool and all(bars > 0 and count > 0 for bars, count in pool), (
                f"{self.name}: the {where} length pool {pool} must count real bar lengths")

    @property
    def device(self) -> str:
        """The kind its first interior phase takes -- a sequence where it writes them, else a spin."""
        return SEQUENCE if self.sequences else TRAVEL_SPIN

    def fillers(self) -> tuple[tuple[str, int], ...]:
        """The interior vocabulary with the sequences removed: what the non-sequence slots draw from."""
        return tuple((kind, count) for kind, count in self.interior if kind != SEQUENCE)


@dataclass(frozen=True)
class ArchetypePhase:
    """One realised phase: its kind and its bars, 1-based and inclusive."""
    kind:      str
    first_bar: int
    last_bar:  int


@dataclass(frozen=True)
class ArchetypeLayout:
    """A realised form: the phases in order, and the length they add up to.

    The length is a CONSEQUENCE. It is the sum of the phases drawn, never a quantity drawn first and
    reconciled with them afterwards, which is what "an archetype scales by adding phases" means when
    it is taken literally."""
    archetype: str
    phases:    tuple[ArchetypePhase, ...]

    def __post_init__(self) -> None:
        assert len(self.phases) >= 3, f"{self.archetype}: {len(self.phases)} phases is not a form"
        assert self.phases[0].kind == OPENING and self.phases[-1].kind == CLOSE, (
            f"{self.archetype}: the opening and the close are positional and these are "
            f"{self.phases[0].kind} and {self.phases[-1].kind}")
        assert self.phases[0].first_bar == 1, f"{self.archetype}: a piece opens at bar 1"
        assert all(a.last_bar + 1 == b.first_bar for a, b in zip(self.phases, self.phases[1:])), (
            f"{self.archetype}: the phases leave a gap or overlap")
        travel = [i for i, p in enumerate(self.phases) if p.kind == TRAVEL_SPIN]
        home = [i for i, p in enumerate(self.phases) if p.kind == HOME_SPIN]
        assert not travel or not home or max(travel) < min(home), (
            f"{self.archetype}: a travelling spin follows a home spin -- the piece comes home and "
            f"then leaves again, which no prelude in the family does")

    @property
    def bars(self) -> int:
        return self.phases[-1].last_bar
