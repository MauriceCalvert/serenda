"""E1-E5, the entry family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, S9 Tier A).

Every must-reject is ONE mutation of the faithful hand-laid surface (``tests.woven_surface_fixture.faithful``), its
pitches from the fixture's own map; every member the family reads is pinned both ways where it applies (unrecorded ->
UNRECORDED, pending -> PENDING with its member, lawful -> no breach, unlawful -> UNLAWFUL)."""
from dataclasses import replace
from fractions import Fraction

from checker.woven_entry_fidelity import entry_breaches
from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation import EditKind, NoteEdit
from common.domain_realisation_entry import Recorded
from tests.woven_surface_fixture import (
    BAR, faithful, fidelity_input, lay, moved, mutated, pitch_of, subject, without)

_Q: Fraction = Fraction(1, 4)
_BAR3: Fraction = 2 * BAR


def _of(inp: FidelityInput, fact: str) -> list[FidelityBreach]:
    return [b for b in entry_breaches(inp) if b.fact == fact]


def _relaid(inp: FidelityInput, voice: int, start: Fraction, notes: list[Note]) -> list[Note]:
    """*inp*'s notes with part *voice*'s bar from *start* replaced by *notes*."""
    return [n for n in inp.notes if not (n.voice == voice and start <= n.onset < start + BAR)] + notes


def _with_row(inp: FidelityInput, bar: int, **changes) -> FidelityInput:
    rows = tuple(replace(r, **changes) if r.bar == bar else r for r in inp.record.entries)
    return mutated(inp, record=replace(inp.record, entries=rows))


def _one(breaches: list[FidelityBreach], status: BreachStatus, member: Deviation | None) -> None:
    assert [(b.status, b.member) for b in breaches] == [(status, member)], [b.line for b in breaches]


def check_faithful_admits() -> None:
    assert entry_breaches(faithful()) == []


# E1 entry_placed
def check_e1_rejects_a_missing_row() -> None:
    inp = faithful()
    inp = mutated(inp, record=replace(inp.record, entries=inp.record.entries[:2]))
    _one(_of(inp, "E1"), BreachStatus.UNRECORDED, None)


def check_e1_rejects_a_row_whose_subject_is_not_sounding() -> None:
    inp = faithful()
    _one(_of(mutated(inp, notes=_relaid(inp, 0, _BAR3, [])), "E1"), BreachStatus.UNRECORDED, None)


# E2 entry_part
def _swapped_bar3(inp: FidelityInput) -> list[Note]:
    """Bar 3 with the subject in part 1 and the countersubject in part 0 (pitches by the fixture's map)."""
    notes = [n for n in inp.notes if n.onset < _BAR3]
    cs = lay(degrees=inp.pair.cs1_degrees, levels=inp.pair.cs1_pitch_levels, durations=inp.pair.cs1_durations,
             voice=0, onset=_BAR3, key="C", octave=5)
    return notes + cs + subject(inp.pair, voice=1, onset=_BAR3, key="C", octave=4)


def check_e2_rejects_the_subject_in_another_part_unrecorded() -> None:
    inp = faithful()
    inp = _with_row(mutated(inp, notes=_swapped_bar3(inp)), 3, lead=1)
    _one(_of(inp, "E2"), BreachStatus.UNRECORDED, None)


def check_e2_rejects_a_record_claiming_the_wrong_lead() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=_swapped_bar3(inp)), "E2")
    assert any("record names lead part 0" in b.detail for b in found), [b.line for b in found]


def check_e2_stretto_lead_differing_is_unlawful_r19() -> None:
    inp = faithful()
    inp = _with_row(mutated(inp, notes=_swapped_bar3(inp)), 3, lead=1, kind="stretto", planned_treatment="stretto")
    _one(_of(inp, "E2"), BreachStatus.UNLAWFUL, Deviation.STRETTO_PARTS_FIXED)


def check_e2_admits_a_stretto_on_the_planned_lead() -> None:
    assert _of(_with_row(faithful(), 3, kind="stretto", planned_treatment="stretto"), "E2") == []


# E3 entry_onset_grid_whole
def check_e3_rejects_a_missing_note() -> None:
    inp = faithful()
    _one(_of(mutated(inp, notes=without(inp.notes, 0, _BAR3 + _Q)), "E3"), BreachStatus.UNRECORDED, None)


def check_e3_rejects_a_late_note() -> None:
    inp = faithful()
    notes = [replace(n, onset=n.onset + Fraction(1, 16)) if (n.voice, n.onset) == (0, _BAR3 + 2 * _Q) else n
             for n in inp.notes]
    found = _of(mutated(inp, notes=notes), "E3")
    _one(found, BreachStatus.UNRECORDED, None)
    assert "note 2 late" in found[0].detail


def check_e1_rejects_the_line_a_semiquaver_late() -> None:
    inp = faithful()
    late = [replace(n, onset=n.onset + Fraction(1, 16)) if n.voice == 0 and n.onset >= _BAR3 else n
            for n in inp.notes]
    _one(_of(mutated(inp, notes=late), "E1"), BreachStatus.UNRECORDED, None)


def check_e3_rejects_an_unedited_shortening() -> None:
    inp = faithful()
    notes = moved(inp.notes, 0, _BAR3 + _Q, duration=Fraction(1, 64))
    _one(_of(mutated(inp, notes=notes), "E3"), BreachStatus.UNRECORDED, None)


def check_e3_rejects_a_wrong_degree() -> None:
    """C-D-E-C answered C-D-F-C: labels true, the contour bent."""
    inp = faithful()
    notes = moved(inp.notes, 0, _BAR3 + 2 * _Q, pitch=pitch_of(38, "C"), degree=4)
    _one(_of(mutated(inp, notes=notes), "E3"), BreachStatus.UNRECORDED, None)


def check_e3_rejects_an_unrecorded_octave_drop() -> None:
    inp = faithful()
    notes = moved(inp.notes, 0, _BAR3 + _Q, pitch=pitch_of(36, "C") - 12)
    _one(_of(mutated(inp, notes=notes), "E3"), BreachStatus.UNRECORDED, None)


def _edited(inp: FidelityInput, kind: EditKind, after: Fraction | None) -> FidelityInput:
    """Bar 3's subject note 1 edited by *kind* (deleted when *after* is None), the edit recorded beside it."""
    key = (0, _BAR3 + _Q)
    note = next(n for n in inp.notes if (n.voice, n.onset) == key)
    notes = without(inp.notes, *key) if after is None else moved(inp.notes, *key, duration=after)
    edit = NoteEdit(0, key[1], kind, (note.pitch, note.duration), None if after is None else (note.pitch, after))
    return mutated(inp, notes=notes, edits=[edit])


def check_e3_clip_on_the_subject_is_unlawful() -> None:
    _one(_of(_edited(faithful(), EditKind.CLIP, Fraction(1, 8)), "E3"), BreachStatus.UNLAWFUL,
         Deviation.CLIP_THEMATIC)


def check_e3_fragen_cut_on_the_subject_is_unlawful() -> None:
    _one(_of(_edited(faithful(), EditKind.FRAGEN_CUT, Fraction(1, 8)), "E3"), BreachStatus.UNLAWFUL,
         Deviation.FRAGEN_CUT_THEMATIC)


def check_e3_breath_delete_on_the_subject_is_pending_r9() -> None:
    _one(_of(_edited(faithful(), EditKind.BREATH_DELETE, None), "E3"), BreachStatus.UNLAWFUL,
         Deviation.BREATH_DELETE)


def check_e3_admits_a_recorded_breath_short() -> None:
    assert _of(_edited(faithful(), EditKind.BREATH_SHORT, Fraction(1, 8)), "E3") == []


def check_e3_admits_a_recorded_lift() -> None:
    inp = faithful()
    key = (0, _BAR3 + _Q)
    note = next(n for n in inp.notes if (n.voice, n.onset) == key)
    lift = NoteEdit(0, key[1], EditKind.LIFT, (note.pitch, note.duration), (note.pitch + 12, note.duration))
    assert entry_breaches(mutated(inp, notes=moved(inp.notes, *key, pitch=note.pitch + 12), edits=[lift])) == []


# E4 entry_key_and_level
def _bar3_at(inp: FidelityInput, **kw) -> list[Note]:
    return _relaid(inp, 0, _BAR3, subject(inp.pair, voice=0, onset=_BAR3, octave=5, **kw))


def check_e4_rejects_an_unrecorded_level() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=_bar3_at(inp, key="C", level=1)), "E4")
    assert found and all(b.status == BreachStatus.UNRECORDED for b in found), [b.line for b in found]


def check_e4_recorded_level_substitution_is_unlawful() -> None:
    inp = faithful()
    said = (Recorded(Deviation.LEVEL_SUBSTITUTED, "level +1"),)
    inp = _with_row(mutated(inp, notes=_bar3_at(inp, key="C", level=1)), 3, level=1, deviations=said)
    _one(_of(inp, "E4"), BreachStatus.UNLAWFUL, Deviation.LEVEL_SUBSTITUTED)


def check_e4_rejects_a_level_substitution_recorded_but_not_sounding() -> None:
    inp = _with_row(faithful(), 3, deviations=(Recorded(Deviation.LEVEL_SUBSTITUTED, "level +1"),))
    _one(_of(inp, "E4"), BreachStatus.UNRECORDED, None)


def check_e4_rejects_a_block_labelled_off_the_planned_key() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=_bar3_at(inp, key="G")), "E4")
    assert any("labelled ['G']" in b.detail for b in found), [b.line for b in found]


def _inversion(inp: FidelityInput, axis: int) -> FidelityInput:
    """Bar 3's subject inverted about *axis* (first degree ((axis - (d0 - 1)) % 7) + 1), its row an inversion."""
    first = ((axis - (inp.pair.subject_degrees[0] - 1)) % 7) + 1
    notes = _relaid(inp, 0, _BAR3, lay(degrees=[first], levels=inp.pair.subject_pitch_levels, durations=inp.pair.
                                       subject_durations, voice=0, onset=_BAR3, key="C", octave=5, inverted=True))
    return _with_row(mutated(inp, notes=notes), 3, kind="inversion", planned_treatment="inversion", axis=axis)


def check_e4_admits_an_inversion_its_record_reproduces() -> None:
    assert entry_breaches(_inversion(faithful(), 3)) == []


def check_e4_rejects_an_inversion_whose_axis_lies() -> None:
    found = _of(_with_row(_inversion(faithful(), 3), 3, axis=2), "E4")
    assert found and all(b.status == BreachStatus.UNRECORDED for b in found), [b.line for b in found]


# E5 exposition_answer
def _answer(inp: FidelityInput, **kw) -> list[Note]:
    return _relaid(inp, 1, BAR, subject(inp.pair, voice=1, onset=BAR, octave=4, **kw))


def check_e5_rejects_an_answer_at_plus_one() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=_answer(inp, key="G", level=1)), "E5")
    assert found and all(b.status == BreachStatus.UNRECORDED for b in found), [b.line for b in found]


def check_e5_rejects_an_octave_copy_in_the_home_key() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=_answer(inp, key="C")), "E5")
    assert any("planned key G" in b.detail for b in found), [b.line for b in found]


def _tonal(inp: FidelityInput, answer_type: str, said: bool) -> FidelityInput:
    """The bar-2 answer planned with a tonal head (key windows), on a pair of *answer_type*, THR recorded or not."""
    windows = ((Fraction(0), "C"), (_Q, "G"))
    entries = [replace(e, key_windows=windows) if e.bar == 2 else e for e in inp.plan.entries]
    record = replace(inp.record, entries=tuple(
        replace(r, deviations=(Recorded(Deviation.TONAL_HEAD_REAL, "stated real"),) if said and r.bar == 2 else ())
        for r in inp.record.entries))
    return fidelity_input(plan=replace(inp.plan, entries=entries), pair=replace(inp.pair, answer_type=answer_type),
                          notes=inp.notes, record=record)


def check_e5_admits_a_real_answer_with_tonal_head_real_on_a_tonal_pair() -> None:
    assert entry_breaches(_tonal(faithful(), "tonal", said=True)) == []


def check_e5_reads_stale_tonal_windows_under_a_real_pair_as_plan_residue() -> None:
    """A real substitute under a plan built on a tonal subject: the windows are the plan's residue, not a
    real-stated tonal head -- unlawful since his R17 (a substitute plays its own plan)."""
    _one(_of(_tonal(faithful(), "real", said=True), "E5"), BreachStatus.UNLAWFUL, Deviation.PLAN_PAIR_RESIDUE)


def check_e5_rejects_tonal_head_real_where_the_plan_keys_no_tonal_head() -> None:
    inp = faithful()
    record = replace(inp.record, entries=tuple(
        replace(r, deviations=(Recorded(Deviation.TONAL_HEAD_REAL, "stated real"),)) if r.bar == 2 else r
        for r in inp.record.entries))
    found = _of(mutated(inp, record=record), "E5")
    _one(found, BreachStatus.UNRECORDED, None)
    assert "misapplied" in found[0].detail


def check_e5_rejects_a_real_answer_under_a_tonal_head_unrecorded() -> None:
    _one(_of(_tonal(faithful(), "tonal", said=False), "E5"), BreachStatus.UNRECORDED, None)
