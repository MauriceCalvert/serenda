"""Tier A for the STAGE family (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks S1, S2, S3, S5): each check
rejects one mutation of the faithful hand-laid piece (``tests.woven_surface_fixture``) and admits its lawful variant;
each member it reads is pinned both ways. Bar 3 (onset 2) sounds the subject in part 0 (C5 D5 E5 C5, role S) over
CS1 in part 1 (C4 B3 C4 E4, role CS1), crotchets."""
from dataclasses import replace
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from checker.woven_stage_fidelity import stage_breaches
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation import EditKind, NoteEdit
from common.domain_realisation_entry import BlockSpelling
from common.testing.dto_builders import a_cadence_spec
from tests.woven_surface_fixture import faithful, fidelity_input, moved, mutated, without

_CS: tuple[int, Fraction] = (1, Fraction(5, 2))     # CS1 C4 (60), a crotchet
_SUBJ: tuple[int, Fraction] = (0, Fraction(5, 2))   # subject E5 (76), a crotchet
_Q: Fraction = Fraction(1, 4)
_E: Fraction = Fraction(1, 8)


def _of(inp: FidelityInput, fact: str) -> list[FidelityBreach]:
    return [b for b in stage_breaches(inp) if b.fact == fact]


def _edited(key: tuple[int, Fraction], kind: EditKind, after: tuple[int, Fraction] | None, *, drawn: int | None = None,
            record_it: bool = True) -> FidelityInput:
    """The faithful piece whose note at *key* a stage left at *after* (the body and the final notes agree), with the
    blocks as drawn kept in a spelling (the note drawn at pitch *drawn* when given) and the edit recorded or not."""
    inp = faithful()
    was = next(b for b in inp.record.body if (b.voice, b.onset) == key)
    pre = tuple(replace(b, pitch=drawn) if (b.voice, b.onset) == key and drawn is not None else b
                for b in inp.record.body)
    body = tuple(replace(b, pitch=after[0], duration=after[1]) if (b.voice, b.onset) == key else b
                 for b in inp.record.body)
    edit = NoteEdit(key[0], key[1], kind, (drawn if drawn is not None else was.pitch, was.duration), after)
    record = replace(inp.record, body=body, edits=(edit,) if record_it else (),
                     spellings=(BlockSpelling(start=Fraction(0), end=Fraction(3), pre=pre),))
    return mutated(inp, notes=moved(inp.notes, *key, pitch=after[0], duration=after[1]), record=record)


def check_faithful_admitted() -> None:
    assert stage_breaches(faithful()) == []


def check_s1_admits_a_recorded_companion_clip() -> None:
    assert stage_breaches(_edited(_CS, EditKind.CLIP, (60, _E))) == []


def check_s1_rejects_a_clip_on_the_subject() -> None:
    found = _of(_edited(_SUBJ, EditKind.CLIP, (76, _E)), "S1")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNLAWFUL, Deviation.CLIP_THEMATIC)], found


def check_s1_rejects_an_unrecorded_clip() -> None:
    found = _of(_edited(_CS, EditKind.CLIP, (60, _E), record_it=False), "S1")
    assert [(b.part, b.status, b.member) for b in found] == [(1, BreachStatus.UNRECORDED, None)], found


def check_s1_rejects_a_clip_that_moves_a_pitch() -> None:
    found = _of(_edited(_CS, EditKind.CLIP, (62, _E)), "S1")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found


def check_s1_rejects_a_clip_record_the_body_contradicts() -> None:
    inp = _edited(_CS, EditKind.CLIP, (60, _E))
    body = tuple(replace(b, duration=_Q) if (b.voice, b.onset) == _CS else b for b in inp.record.body)
    found = _of(mutated(inp, notes=moved(inp.notes, *_CS, duration=_Q), record=replace(inp.record, body=body)), "S1")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found


def check_s2_admits_a_recorded_dwell_lift() -> None:
    assert stage_breaches(_edited(_CS, EditKind.LIFT, (48, _Q), drawn=36)) == []


def check_s2_rejects_a_lift_inside_a_subject() -> None:
    found = _of(_edited(_SUBJ, EditKind.LIFT, (40, _Q), drawn=28), "S2")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNLAWFUL, Deviation.LIFT_THEMATIC)], found


def check_s2_rejects_an_unrecorded_lift() -> None:
    found = _of(_edited(_CS, EditKind.LIFT, (48, _Q), drawn=36, record_it=False), "S2")
    assert [(b.part, b.status, b.member) for b in found] == [(1, BreachStatus.UNRECORDED, None)], found


def check_s2_rejects_a_lift_from_above_the_muddy_floor() -> None:
    found = _of(_edited(_CS, EditKind.LIFT, (72, _Q), drawn=60), "S2")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found


def _breathed(key: tuple[int, Fraction], after: tuple[int, Fraction] | None) -> FidelityInput:
    inp = faithful()
    was = next(n for n in inp.notes if (n.voice, n.onset) == key)
    notes = without(inp.notes, *key) if after is None else moved(inp.notes, *key, pitch=after[0], duration=after[1])
    kind = EditKind.BREATH_DELETE if after is None else EditKind.BREATH_SHORT
    return mutated(inp, notes=notes, edits=(NoteEdit(key[0], key[1], kind, (was.pitch, was.duration), after),))


def check_s3_admits_a_breath_shortening_a_companion() -> None:
    assert stage_breaches(_breathed(_CS, (60, _E))) == []


def check_s3_rejects_a_breath_deleting_the_subjects_last_note() -> None:
    found = stage_breaches(_breathed((0, Fraction(11, 4)), None))
    assert [(b.fact, b.status, b.member) for b in found] == [
        ("S3", BreachStatus.UNLAWFUL, Deviation.BREATH_DELETE)], found


def check_s3_rejects_a_breath_edit_that_lengthens() -> None:
    found = _of(_breathed(_CS, (60, Fraction(1, 2))), "S3")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found


def check_s5_rejects_a_stage_deleting_a_note() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=without(inp.notes, *_CS)), "S5")
    assert [(b.part, b.status) for b in found] == [(1, BreachStatus.UNRECORDED)], found


def check_s5_rejects_a_shifted_onset() -> None:
    inp = faithful()
    shifted = [replace(n, onset=n.onset + Fraction(1, 16)) if (n.voice, n.onset) == _CS else n for n in inp.notes]
    found = _of(mutated(inp, notes=shifted), "S5")
    assert sorted("added" in b.detail for b in found) == [False, True], found


def check_s5_rejects_an_added_statement() -> None:
    inp = faithful()
    extra = [replace(n, voice=1, onset=n.onset - 2, pitch=n.pitch - 12) for n in inp.notes
             if n.voice == 0 and n.onset >= 2]
    found = _of(mutated(inp, notes=list(inp.notes) + extra), "S5")
    assert len(found) == 4 and all("added" in b.detail for b in found), found


def _closed(seat_shift: int) -> FidelityInput:
    """The faithful piece with a one-bar final cadence (bar 4) past its three body bars, part 0 sounding the
    recomputed cadence an octave up (and its last note *seat_shift* semitones more)."""
    inp = faithful()
    close = (Note(pitch=67, onset=Fraction(3), duration=Fraction(1, 2), voice=0, degree=5, local_key="C"),
             Note(pitch=72, onset=Fraction(7, 2), duration=Fraction(1, 2), voice=0, degree=1, local_key="C"),
             Note(pitch=48, onset=Fraction(3), duration=Fraction(1), voice=1, degree=1, local_key="C"))
    sounded = [replace(n, pitch=n.pitch + 12 + (seat_shift if n.onset == Fraction(7, 2) else 0)) if n.voice == 0
               else n for n in close]
    plan = replace(inp.plan, total_bars=4, cadences=[a_cadence_spec(bar=4, bars=1)])
    return fidelity_input(plan=plan, pair=inp.pair, notes=list(inp.notes) + sounded, record=inp.record,
                          cadences={4: close})


def check_s5_admits_the_final_cadence_at_one_seat_per_part() -> None:
    assert _of(_closed(0), "S5") == []


def check_s5_rejects_a_final_cadence_at_two_seats() -> None:
    found = _of(_closed(12), "S5")
    assert [(b.part, b.status) for b in found] == [(0, BreachStatus.UNRECORDED)] and "seats" in found[0].detail, found
