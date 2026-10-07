"""The formation BINDING, planner-facing (docs/Tier3_Design/nvoice_parts.md S2.3): the formation and each part's
instrument and actuators, as a consort binds them. Split out of `common.domain_formation` (M008) when the formation
gained its principal rule (K3); the render-facing half of a consort is `mix.consort.ConsortMix`."""
from dataclasses import dataclass

from common.domain_formation import Formation


@dataclass(frozen=True)
class PartBinding:
    """One consort row, planner-facing: the part it binds, the instrument stem (`data/instruments/<stem>.yaml`)
    and the actuators the part is seated on -- empty when the instrument has one actuator, one name for a held or
    seated hand (nvoice_parts.md S2.3). A list of two or more is a HAND-FREE keyboard part (built at KB3.1, a
    `band: body` part only: `mix.consort_actuators`)."""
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

    @property
    def single_line_stems(self) -> tuple[str, ...] | None:
        """Each part's instrument stem when the binding seats some part on a ONE-actuator instrument -- a single-line
        player, whose row names no actuator (`mix.consort_actuators._check_voice` guarantees a row names an actuator
        exactly when its instrument declares two or more, and every consort load runs it) -- else None: every part on
        a keyboard's hand, or the default binding. The canon's voice bodies, the canon compass and the library draw's
        consort gates read it (nvoice_parts.md S10.6 item 158); a keyboard's hand-bound part contributes the
        keyboard's stem (flute_harpsichord: the flute, then the harpsichord per hand)."""
        if all(r.actuators for r in self.rows):
            return None
        return self.instruments

    @property
    def thematic_line_stems(self) -> tuple[str, ...] | None:
        """`single_line_stems` cut to the THEMATIC parts (the formation's `eligible`, in part order): the players a
        subject line can be seated on. The library draw's consort gates read it -- a part outside `eligible` never
        states the subject (docs/Tier3_Design/trio_continuo.md S3), so its compass must not narrow the pool. Equal to
        `single_line_stems` on every formation whose parts are all eligible: every shipped one."""
        stems: tuple[str, ...] | None = self.single_line_stems
        if stems is None:
            return None
        eligible: frozenset[str] = frozenset(self.formation.eligible)
        return tuple(stem for row, stem in zip(self.rows, stems) if row.part in eligible)
