"""E16, the line family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, S9 Tier A): the
countersubjects under every planned entry and the exposition recipe.

Every must-reject is ONE mutation of the faithful hand-laid surface (``tests.woven_surface_fixture.faithful``: CS1 C B
C E crotchets under the bar-2 answer in part 0 and under the bar-3 statement in part 1), its pitches from the
fixture's own map; every member the check reads is pinned both ways where it applies."""
from dataclasses import replace
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from checker.woven_line_fidelity import line_breaches
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation import BodyNote, EditKind, FreeOwner, NoteEdit
from common.domain_realisation_entry import LineRealisation
from common.testing.dto_builders import a_slot
from tests.woven_surface_fixture import BAR, a_line, cs1, faithful, fidelity_input, moved, mutated, pitch_of, without

_Q: Fraction = Fraction(1, 4)
_BAR3: Fraction = 2 * BAR


def _one(breaches: list[FidelityBreach], status: BreachStatus, member: Deviation | None) -> None:
    assert [(b.status, b.member) for b in breaches] == [(status, member)], [b.line for b in breaches]


def _with_lines(inp: FidelityInput, bar: int, lines: tuple[LineRealisation, ...]) -> FidelityInput:
    rows = tuple(replace(r, lines=lines) if r.bar == bar else r for r in inp.record.entries)
    return mutated(inp, record=replace(inp.record, entries=rows))


def _cs_bar3(inp: FidelityInput, notes: list[Note], **line) -> FidelityInput:
    """*inp* with bar 3's CS1 (part 1) replaced by *notes* and its line row by ``a_line(1, "CS1")`` changed by *line*."""
    kept = [n for n in inp.notes if not (n.voice == 1 and _BAR3 <= n.onset)]
    out = mutated(inp, notes=kept + notes)
    return _with_lines(out, 3, (a_line(0), replace(a_line(1, "CS1"), **line)))


def _cs(inp: FidelityInput, **kw) -> list[Note]:
    return cs1(inp.pair, voice=1, key="C", octave=4, **{"onset": _BAR3, **kw})


def check_faithful_admits() -> None:
    assert line_breaches(faithful()) == []


def check_rejects_a_countersubject_head_dropped_unrecorded() -> None:
    inp = faithful()
    _one(line_breaches(mutated(inp, notes=without(inp.notes, 1, _BAR3))), BreachStatus.UNRECORDED, None)


def check_admits_a_recorded_head_breath() -> None:
    inp = faithful()
    assert line_breaches(_cs_bar3(inp, _cs(inp)[1:], breath=(1, 0))) == []


def check_admits_a_recorded_tail_breath() -> None:
    inp = faithful()
    assert line_breaches(_cs_bar3(inp, _cs(inp)[:-1], breath=(0, 1))) == []


def check_rejects_a_breath_recorded_on_a_note_that_sounds() -> None:
    inp = faithful()
    found = line_breaches(_cs_bar3(inp, _cs(inp), breath=(0, 1)))
    _one(found, BreachStatus.UNRECORDED, None)
    assert "sounds where the record rests it" in found[0].detail


def check_admits_a_displacement_dropping_its_tail_by_the_rule() -> None:
    """Displaced 1/4, CS1 (four crotchets) drops one tail note to end by the bar line."""
    inp = faithful()
    assert line_breaches(_cs_bar3(inp, _cs(inp, onset=_BAR3 + _Q)[:-1], displacement=_Q)) == []


def check_rejects_a_displaced_line_keeping_its_tail() -> None:
    """The kept tail overhangs the bar line, so the grid is widened one bar to read its label."""
    inp = faithful()
    grid = inp.plan.harmonic_grid
    wide = replace(grid, slots=grid.slots + (a_slot(start=3 * BAR, end=4 * BAR, local_key="C"),))
    inp = fidelity_input(plan=replace(inp.plan, harmonic_grid=wide), pair=inp.pair, notes=inp.notes, record=inp.record)
    found = line_breaches(_cs_bar3(inp, _cs(inp, onset=_BAR3 + _Q), displacement=_Q))
    _one(found, BreachStatus.UNRECORDED, None)
    assert "note 3 sounds where the record rests it" in found[0].detail


def check_rejects_a_countersubject_at_another_level() -> None:
    inp = faithful()
    found = line_breaches(_cs_bar3(inp, _cs(inp, level=1)))
    _one(found, BreachStatus.UNRECORDED, None)
    assert "level 1" in found[0].detail


def check_rejects_a_wrong_countersubject_note() -> None:
    inp = faithful()
    notes = moved(inp.notes, 1, _BAR3 + _Q, pitch=pitch_of(29, "C"), degree=2)
    _one(line_breaches(mutated(inp, notes=notes)), BreachStatus.UNRECORDED, None)


def _edited(kind: EditKind, after: Fraction | None) -> FidelityInput:
    """Bar 3's CS1 note 1 edited by *kind* (deleted when *after* is None), the edit recorded beside it."""
    inp = faithful()
    key = (1, _BAR3 + _Q)
    note = next(n for n in inp.notes if (n.voice, n.onset) == key)
    notes = without(inp.notes, *key) if after is None else moved(inp.notes, *key, duration=after)
    edit = NoteEdit(1, key[1], kind, (note.pitch, note.duration), None if after is None else (note.pitch, after))
    return mutated(inp, notes=notes, edits=[edit])


def check_rejects_a_presence_rest_drop_unrecorded() -> None:
    inp = faithful()
    _one(line_breaches(mutated(inp, notes=without(inp.notes, 1, _BAR3 + _Q))), BreachStatus.UNRECORDED, None)


def check_admits_a_recorded_silence_drop() -> None:
    assert line_breaches(_edited(EditKind.SILENCE_DROP, None)) == []


def check_admits_a_recorded_silence_cut_and_clip() -> None:
    assert line_breaches(_edited(EditKind.SILENCE_CUT, Fraction(1, 8))) == []
    assert line_breaches(_edited(EditKind.CLIP, Fraction(1, 8))) == []


def check_breath_delete_on_a_countersubject_is_pending_r9() -> None:
    _one(line_breaches(_edited(EditKind.BREATH_DELETE, None)), BreachStatus.UNLAWFUL, Deviation.BREATH_DELETE)


def check_fragen_cut_on_a_countersubject_is_pending_r20() -> None:
    _one(line_breaches(_edited(EditKind.FRAGEN_CUT, Fraction(1, 8))), BreachStatus.PENDING, Deviation.FRAGEN_CUT)


def _paced(inp: FidelityInput, degrees_kept: tuple[int, ...]) -> list[Note]:
    """Bar 3's CS1 sounded on a minim pace: notes 0 and 2 held a minim each (``weave_pace.paced_notes``)."""
    whole = _cs(inp)
    return [replace(whole[i], duration=2 * _Q) for i in degrees_kept]


def check_admits_a_paced_countersubject() -> None:
    inp = faithful()
    assert line_breaches(_cs_bar3(inp, _paced(inp, (0, 2)), paced=True)) == []


def check_rejects_a_paced_countersubject_off_its_line() -> None:
    inp = faithful()
    notes = _paced(inp, (0, 2))
    notes[1] = replace(notes[1], pitch=pitch_of(29, "C"), degree=2)
    _one(line_breaches(_cs_bar3(inp, notes, paced=True)), BreachStatus.UNRECORDED, None)


def check_rejects_a_paced_countersubject_unrecorded() -> None:
    inp = faithful()
    _one(line_breaches(_cs_bar3(inp, _paced(inp, (0, 2)))), BreachStatus.UNRECORDED, None)


def check_rejects_a_countersubject_the_pair_does_not_have() -> None:
    inp = _with_lines(faithful(), 3, (a_line(0), a_line(1, "CS2")))
    found = line_breaches(inp)
    _one(found, BreachStatus.UNRECORDED, None)
    assert "played pair has none" in found[0].detail


def check_rejects_the_exposition_off_the_recipe() -> None:
    """Step 2 must put CS1 in part 0 (the bar-1 lead); the record names it FREE."""
    inp = _with_lines(faithful(), 2, (a_line(0, "FREE"), a_line(1)))
    found = line_breaches(inp)
    _one(found, BreachStatus.UNRECORDED, None)
    assert "the recipe puts CS1 in part 0" in found[0].detail


def check_rejects_the_countersubject_recorded_in_the_wrong_part() -> None:
    """The record says CS1 in part 1 at bar 2, where the answer sounds: the recipe and the notes both refuse it."""
    inp = _with_lines(faithful(), 2, (a_line(0), a_line(1, "CS1")))
    assert len(line_breaches(inp)) == 2, [b.line for b in line_breaches(inp)]


def _free_body(inp: FidelityInput) -> FidelityInput:
    note = BodyNote(voice=1, onset=_BAR3, pitch=48, duration=BAR, degree=1, local_key="C", role="dwell", ficta=0,
                    owner=FreeOwner(bar=3))
    return mutated(inp, record=replace(inp.record, body=inp.record.body + (note,)))


def check_rejects_a_free_part_with_no_row() -> None:
    _one(line_breaches(_free_body(faithful())), BreachStatus.UNRECORDED, None)


def check_admits_a_free_part_with_its_row() -> None:
    inp = _free_body(faithful())
    assert line_breaches(_with_lines(inp, 3, (a_line(0), a_line(1, "CS1"), a_line(1, "FREE")))) == []
