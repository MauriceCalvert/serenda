"""Tier A for the REST family (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks R1-R3): each check rejects one
mutation of the faithful hand-laid piece (``tests.woven_surface_fixture``) and admits the faithful piece or its lawful
variant. Bar 3 (onset 2) sounds the subject in part 0 (C5 D5 E5 C5) over CS1 in part 1 (C4 B3 C4 E4), crotchets."""
from dataclasses import replace
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from checker.woven_rest_fidelity import rest_breaches
from common.domain_presence import PRESENCE_CAUSE_ENTRY, PresenceRest
from common.domain_realisation import EditKind, NoteEdit
from common.domain_deviation import Deviation
from common.domain_realisation_entry import BlockSpelling, Recorded
from tests.woven_surface_fixture import a_line, faithful, fidelity_input, moved, mutated, without

_BAR3: Fraction = Fraction(2)
_Q: Fraction = Fraction(1, 4)


def _of(inp: FidelityInput, fact: str) -> list[FidelityBreach]:
    return [b for b in rest_breaches(inp) if b.fact == fact]


def _with_rest(inp: FidelityInput, part: int, start: Fraction, end: Fraction, **plan_changes) -> FidelityInput:
    plan = replace(inp.plan, presence_rests=(PresenceRest(part=part, start=start, end=end, cause=PRESENCE_CAUSE_ENTRY),),
                   **plan_changes)
    return fidelity_input(plan=plan, pair=inp.pair, notes=inp.notes, record=inp.record)


def _dropped(inp: FidelityInput, keys: list[tuple[int, Fraction]], recorded: bool) -> FidelityInput:
    """*inp* with the notes at *keys* gone from the notes and the body, the blocks as drawn kept in a spelling, and
    their SILENCE_DROP edits when *recorded*."""
    notes = [n for n in inp.notes if (n.voice, n.onset) not in keys]
    body = tuple(b for b in inp.record.body if (b.voice, b.onset) not in keys)
    drops = tuple(NoteEdit(b.voice, b.onset, EditKind.SILENCE_DROP, (b.pitch, b.duration), None)
                  for b in inp.record.body if (b.voice, b.onset) in keys)
    spelling = BlockSpelling(start=_BAR3, end=3 * _BAR3 / 2, pre=tuple(b for b in inp.record.body if b.onset >= _BAR3))
    record = replace(inp.record, body=body, spellings=(spelling,), edits=drops if recorded else ())
    return mutated(inp, notes=notes, record=record)


def check_faithful_admitted() -> None:
    assert rest_breaches(faithful()) == []


def check_r1_rejects_a_companion_note_sounding_in_the_rest() -> None:
    inp = _with_rest(faithful(), 1, _BAR3 + Fraction(1, 2), _BAR3 + Fraction(3, 4))
    found = _of(inp, "R1")
    assert [(b.part, b.status, b.member) for b in found] == [(1, BreachStatus.UNRECORDED, None)], found


def check_r1_admits_a_full_subject_note_held_into_the_rest() -> None:
    assert _of(_with_rest(faithful(), 0, _BAR3 + Fraction(1, 2), _BAR3 + Fraction(3, 4)), "R1") == []


def check_r1_rejects_an_unrecorded_drop_in_the_rest() -> None:
    inp = _with_rest(_dropped(faithful(), [(1, _BAR3 + Fraction(1, 2))], recorded=False), 1,
                     _BAR3 + Fraction(1, 2), _BAR3 + Fraction(3, 4))
    found = _of(inp, "R1")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found
    assert "SILENCE_DROP" in found[0].detail


def check_r1_admits_a_recorded_drop_in_the_rest() -> None:
    inp = _with_rest(_dropped(faithful(), [(1, _BAR3 + Fraction(1, 2))], recorded=True), 1,
                     _BAR3 + Fraction(1, 2), _BAR3 + Fraction(3, 4))
    assert _of(inp, "R1") == []


def check_r1_rejects_a_silence_edit_outside_every_planned_rest() -> None:
    found = _of(_dropped(faithful(), [(1, _BAR3 + Fraction(1, 2))], recorded=True), "R1")
    assert [(b.status, b.member) for b in found] == [(BreachStatus.UNRECORDED, None)], found
    assert "no planned rest" in found[0].detail


def check_r2_rejects_a_line_held_as_one_note() -> None:
    inp = faithful()
    held = moved([n for n in inp.notes if not (n.voice == 1 and n.onset > _BAR3)], 1, _BAR3, duration=Fraction(1))
    found = _of(mutated(inp, notes=held), "R2")
    assert [(b.part, b.bar, b.status) for b in found] == [(1, 3, BreachStatus.UNRECORDED)], found


def check_r2_admits_a_recorded_tail_breath() -> None:
    inp = faithful()
    notes = without(without(inp.notes, 1, _BAR3 + Fraction(1, 2)), 1, _BAR3 + 3 * _Q)
    rows = inp.record.entries[:2] + (replace(inp.record.entries[2], lines=(
        a_line(0), replace(a_line(1, "CS1"), breath=(0, 2)))),)
    assert _of(mutated(inp, notes=notes, record=replace(inp.record, entries=rows)), "R2") == []


def check_r2_admits_a_silence_a_recorded_drop_explains() -> None:
    inp = _dropped(faithful(), [(1, _BAR3 + Fraction(1, 2)), (1, _BAR3 + 3 * _Q)], recorded=True)
    assert _of(inp, "R2") == []


def check_r2_rejects_the_same_silence_unrecorded() -> None:
    inp = _dropped(faithful(), [(1, _BAR3 + Fraction(1, 2)), (1, _BAR3 + 3 * _Q)], recorded=False)
    assert [b.part for b in _of(inp, "R2")] == [1]


def check_r2_admits_a_paced_line_held_by_its_pace() -> None:
    inp = faithful()
    held = moved([n for n in inp.notes if not (n.voice == 1 and n.onset > _BAR3)], 1, _BAR3, duration=Fraction(1))
    rows = inp.record.entries[:2] + (replace(inp.record.entries[2], lines=(
        a_line(0), replace(a_line(1, "CS1"), paced=True))),)
    assert _of(mutated(inp, notes=held, record=replace(inp.record, entries=rows)), "R2") == []


def _free_part_resting(recorded: bool) -> FidelityInput:
    """Bar 3 with part 1 as a four-part weave's FREE part that sounds only its first half bar (weave_free rests where
    no lawful tone exists), its rest recorded as FREE_REST when *recorded*."""
    inp = faithful()
    notes = [n for n in inp.notes if not (n.voice == 1 and n.onset >= _BAR3 + Fraction(1, 2))]
    member = (Recorded(Deviation.FREE_REST, "part 1 rests the half bars [1] of the entry"),) if recorded else ()
    rows = inp.record.entries[:2] + (replace(inp.record.entries[2], lines=(a_line(0), a_line(1, "FREE")),
                                             deviations=member),)
    return mutated(inp, notes=notes, record=replace(inp.record, entries=rows))


def check_r2_admits_a_recorded_free_part_rest() -> None:
    assert _of(_free_part_resting(recorded=True), "R2") == []


def check_r2_rejects_the_same_free_part_rest_unrecorded() -> None:
    assert [(b.part, b.status) for b in _of(_free_part_resting(recorded=False), "R2")] == [(1, BreachStatus.UNRECORDED)]


def check_r3_rejects_an_emptied_half_bar() -> None:
    inp = faithful()
    notes = [n for n in inp.notes if not (n.onset >= _BAR3 + Fraction(1, 2))]
    found = _of(mutated(inp, notes=notes), "R3")
    assert [(b.bar, b.part, b.status) for b in found] == [(3, None, BreachStatus.UNRECORDED)], found


def check_r3_rejects_a_thin_last_body_bar() -> None:
    inp = faithful()
    plan = replace(inp.plan, voice_count=3)
    notes = [n for n in inp.notes if not (n.voice == 1 and n.onset >= _BAR3)]
    found = _of(fidelity_input(plan=plan, pair=inp.pair, notes=notes, record=inp.record), "R3")
    assert len(found) == 1 and "last body bar" in found[0].detail, found


def check_r3_admits_a_fully_woven_body() -> None:
    assert _of(faithful(), "R3") == []
