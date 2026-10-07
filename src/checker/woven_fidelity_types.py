# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The plan-fidelity checks' shared types (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S2, S7): what a check reads
(``FidelityInput``) and what it reports (``FidelityBreach``).

A check is a PURE rule over (plan, played pair, final notes, record): the EXPECTED value comes from a source
independent of the producer -- the plan, the played pair, the grid, a cadence spec read by theory primitives -- and the
record supplies only the engine's free choices and its deviation members. Every difference falls in one of four cases
(``classify``): no member recorded (UNRECORDED), a lawful member (no breach: the check passes), a pending member
(PENDING, traced with its ruling), an unlawful member (UNLAWFUL). Until the operator rules R1-R23 the checks run in
REPORT mode: every breach is traced as an ``L2a Fidelity BREACH`` line and nothing asserts.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

from checker.subject_statement_scan import NoteKey, Reading
from common.domain import FormalPlan, GeneratedSubjectPair, Note
from common.domain_deviation import DEVIATION_STATUS, Deviation, Lawful, Pending, Unlawful
from common.domain_realisation import NoteEdit
from common.domain_realisation_entry import WovenRecord


class BreachStatus(StrEnum):
    UNRECORDED = "unrecorded"
    UNLAWFUL = "unlawful"
    PENDING = "pending"
    REPORT = "report"   # a report-only measure (spec S6 mode Rp): never a breach, never asserted


@dataclass(frozen=True)
class FidelityBreach:
    """One planned fact that does not sound as planned: the check id (``fact``, e.g. "E7"), where (1-based ``bar``,
    ``part`` or None), what was measured (``detail``), the recorded ``member`` (None when nothing explains it) and the
    breach's ``status``."""
    fact: str
    bar: int
    part: int | None
    detail: str
    member: Deviation | None
    status: BreachStatus

    @property
    def line(self) -> str:
        """The trace line (spec S4): ``L2a Fidelity BREACH <member> <status>[ R<n>]: <fact> bar <b> part <p>: ...``."""
        status: object = DEVIATION_STATUS[self.member] if self.member is not None else None
        ruling: str = f" {status.ruling}" if isinstance(status, Pending) else ""
        name: str = self.member.name if self.member is not None else "UNRECORDED"
        part: str = "-" if self.part is None else str(self.part)
        if self.status == BreachStatus.REPORT:
            return f"L2a Fidelity REPORT: {self.fact} bar {self.bar} part {part}: {self.detail}"
        return f"L2a Fidelity BREACH {name} {self.status}{ruling}: {self.fact} bar {self.bar} part {part}: {self.detail}"


def classify(*, fact: str, bar: int, part: int | None, detail: str,
             member: Deviation | None) -> FidelityBreach | None:
    """The breach a measured difference is, given the member the record names for it (None: nothing), or None when
    the member is lawful and the check passes."""
    if member is None:
        return FidelityBreach(fact, bar, part, detail, None, BreachStatus.UNRECORDED)
    status = DEVIATION_STATUS[member]
    if isinstance(status, Lawful):
        return None
    kind: BreachStatus = BreachStatus.PENDING if isinstance(status, Pending) else BreachStatus.UNLAWFUL
    assert isinstance(status, (Pending, Unlawful))
    return FidelityBreach(fact, bar, part, detail, member, kind)


def report(*, fact: str, bar: int, part: int | None, detail: str) -> FidelityBreach:
    """A report-only measure (spec S6 mode Rp: H3, H5, P4, L2): traced, never a breach of the plan."""
    return FidelityBreach(fact, bar, part, detail, None, BreachStatus.REPORT)


def bar_of(onset: Fraction, bar: Fraction) -> int:
    """The 1-based bar holding *onset*."""
    return int(onset // bar) + 1


def unrecorded(fact: str, onset: Fraction, part: int | None, detail: str, bar: Fraction) -> FidelityBreach:
    """A difference no record explains (``classify`` with no member), at the bar holding *onset*."""
    return FidelityBreach(fact, bar_of(onset, bar), part, detail, None, BreachStatus.UNRECORDED)


@dataclass(frozen=True)
class FidelityInput:
    """What every check reads: the ``plan`` the piece was woven to, the ``pair`` that PLAYED, the FINAL ``notes``, the
    woven ``record``, the bar length ``bar``, and the matcher's ``reading`` (the grid and the recorded ficta, lifts
    and edited durations, every edit -- the breath's included -- in ``edits``), and each planned cadence's notes as
    the cadence stage renders them, recomputed independently of the weave (``cadences``, by resolution bar: the
    interior stamps and the final)."""
    plan: FormalPlan
    pair: GeneratedSubjectPair
    notes: Sequence[Note]
    record: WovenRecord
    bar: Fraction
    reading: Reading
    edits: Sequence[NoteEdit]
    cadences: Mapping[int, tuple[Note, ...]]

    def voice_notes(self, voice: int) -> list[Note]:
        return sorted((n for n in self.notes if n.voice == voice), key=lambda n: n.onset)

    def edit_at(self, key: NoteKey) -> Mapping[str, NoteEdit]:
        """The edits naming the note at *key*, by kind."""
        return {e.kind.value: e for e in self.edits if (e.voice, e.onset) == key}
