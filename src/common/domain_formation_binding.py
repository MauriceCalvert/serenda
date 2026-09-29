"""The formation BINDING, planner-facing (docs/Tier3_Design/nvoice_parts.md S2.3): the formation and each part's
instrument and actuators, as a consort binds them. Split out of `common.domain_formation` (M008) when the formation
gained its principal rule (K3); the render-facing half of a consort is `mix.consort.ConsortMix`."""
from dataclasses import dataclass

from common.domain_formation import Formation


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
