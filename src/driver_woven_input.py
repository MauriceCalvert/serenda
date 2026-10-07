# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The plan-fidelity checks' ONE input for a woven piece's final surface (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7),
built by the final-surface attestation (``driver_woven_attest``): the record's ficta, the lifts and every duration an
edit left, the BREATH edits derived as a pure diff of the notes before and after ``apply_breaths`` keyed by (voice,
onset) (a breath never moves an onset: it shortens a note, ``BREATH_SHORT``, or removes it, ``BREATH_DELETE``), and
each planned cadence's notes as the cadence stage renders them (``driver_pipeline.cadence_notes``, independent of the
weave).
"""
from collections.abc import Sequence
from fractions import Fraction

from checker.subject_statement_scan import Reading
from checker.woven_fidelity_types import FidelityInput
from common.domain import FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief, Scoring
from common.domain_realisation import EditKind, NoteEdit
from common.domain_realisation_entry import WovenRecord
from driver_pipeline import cadence_notes


def breath_edits(before: Sequence[Note], after: Sequence[Note]) -> tuple[NoteEdit, ...]:
    """The wind breath's edits: each note it shortened or removed, by (voice, onset) (module docstring)."""
    kept: dict[tuple[int, Fraction], Note] = {(n.voice, n.onset): n for n in after}
    assert len(kept) == len(after) and all((n.voice, n.onset) in {(b.voice, b.onset) for b in before} for n in after), (
        "the breath pass moved an onset or added a note: it may only shorten or remove one")
    out: list[NoteEdit] = []
    for n in before:
        now: Note | None = kept.get((n.voice, n.onset))
        if now is None:
            out.append(NoteEdit(n.voice, n.onset, EditKind.BREATH_DELETE, (n.pitch, n.duration), None))
        elif now.duration != n.duration:
            out.append(NoteEdit(n.voice, n.onset, EditKind.BREATH_SHORT, (n.pitch, n.duration), (now.pitch, now.duration)))
    return tuple(out)


def fidelity_input(*, plan: FormalPlan, pair: GeneratedSubjectPair, record: WovenRecord, pre_breath: Sequence[Note],
                   notes: Sequence[Note], brief: ResolvedBrief, scoring: Scoring) -> FidelityInput:
    """The checks' one input for the final *notes* (module docstring)."""
    edits: tuple[NoteEdit, ...] = tuple(record.edits) + breath_edits(pre_breath, notes)
    reading = Reading(grid=plan.harmonic_grid, ficta={(b.voice, b.onset): b.ficta for b in record.body if b.ficta},
                      lifts=frozenset((e.voice, e.onset) for e in edits if e.kind == EditKind.LIFT),
                      edited={(e.voice, e.onset): e.after[1] for e in edits if e.after is not None})
    cadences = {c.bar: tuple(cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring)) for c in plan.cadences}
    return FidelityInput(plan=plan, pair=pair, notes=list(notes), record=record, bar=plan.bar_length, reading=reading,
                         edits=edits, cadences=cadences)
