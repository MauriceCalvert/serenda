"""P1-P4, the plan-fidelity register checks (``weave.weave_fidelity_register``; plan_fidelity_spec.md S6 rows
[33]-[36]), on the certified Example-A complex (``weave_complex.example_a``: A minor, 4/4, parts 0-2 top to bottom).

Every surface is hand-laid by the shared fixture's own degree -> pitch map (``lay``), never by the engine (E008). The
subject of Example A spans E..E an octave up: laid in A minor it sounds E2-E3 at octave 1, E3-E4 at octave 2, E4-E5
at octave 3, E5-E6 at octave 4. A must-reject is ONE change of its admit.
"""
from dataclasses import replace
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_part_homes import PartHome, PartHomes
from common.domain_realisation import EditKind, EntryOwner, NoteEdit
from common.domain_realisation_entry import WovenRecord
from common.pair_relations_load import load_pair_relations
from common.testing.dto_builders import a_arc, a_entry_spec, a_grid, a_pair, a_plan, a_slot
from tests.woven_surface_fixture import a_line, an_entry_row, body_of, fidelity_input, lay, moved, mutated
from weave.weave_complex import WeaveComplex, example_a
from weave.weave_fidelity_register import register_breaches
from weave.weave_veto import WeaveVeto

_NO_HOMES: PartHomes = PartHomes(homes=())
_UNBOUNDED_APEX: dict[int, int] = {0: 84, 1: 77, 2: 67}
# Example A's subject perforates under this arc: its best seat pokes over the apex in every part (part 0 by 6 at
# E4-E5, part 1 by 4 at E3-E4, part 2 by 2 at E2-E3).
_PERFORATED_APEX: dict[int, int] = {0: 70, 1: 60, 2: 50}
_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)


def _subject(*, part: int, octave: int, onset: Fraction = Fraction(0)) -> list[Note]:
    s = example_a().lines[0]
    return lay(degrees=s.degrees, levels=s.pitch_levels, durations=s.durations, voice=part, onset=onset, key="Am",
               octave=octave)


def _piece(notes: list[Note], *, apex: dict[int, int] = _UNBOUNDED_APEX, rows: tuple = (),
           roles: dict | None = None, edits: tuple[NoteEdit, ...] = ()) -> FidelityInput:
    """A two-bar piece, its body bar 1 and its close bar 2, the record's body every note (owned by its bar's entry)."""
    plan = a_plan(voice_count=3, total_bars=2, body_bars=1, entries=[a_entry_spec(local_key="Am")], cadences=[],
                  arc=a_arc(register_apex=apex), harmonic_grid=a_grid(slots=(
                      a_slot(start=Fraction(0), end=Fraction(2), local_key="Am", root_pc=9,
                             chord_pcs=frozenset({9, 0, 4})),)))
    record = WovenRecord(entries=rows, stamps=(), episodes=(), edits=(), spellings=(),
                         body=body_of(notes, {1: EntryOwner(bar=1), 2: EntryOwner(bar=2)}, roles or {}))
    return fidelity_input(plan=plan, pair=a_pair(), notes=notes, record=record, edits=edits)


def _entry(part: int) -> tuple:
    return (an_entry_row(bar=1, lead=part, lines=(a_line(part),)),)


def _facts(found: list[FidelityBreach]) -> list[tuple]:
    return [(b.fact, b.member, b.status, b.part) for b in found]


# --- P1 entries under the apex -------------------------------------------------------------------------------------

def check_p1_a_subject_under_its_apex_is_admitted() -> None:
    inp = _piece(_subject(part=2, octave=1), apex={0: 84, 1: 77, 2: 56}, rows=_entry(2))
    assert register_breaches(inp, cx=example_a(), homes=_NO_HOMES) == []


def check_p1_a_subject_seated_an_octave_above_a_seat_under_the_apex_is_unrecorded() -> None:
    """E3-E4 in the bass over an apex of 56, where E2-E3 fits under it: no perforation explains the octave."""
    found = register_breaches(_piece(_subject(part=2, octave=2), apex={0: 84, 1: 77, 2: 56}, rows=_entry(2)),
                              cx=example_a(), homes=_NO_HOMES)
    assert _facts(found) == [("P1", None, BreachStatus.UNRECORDED, 2)], found
    assert "8 above the planned apex 56" in found[0].detail


def check_p1_a_perforating_subject_at_its_best_seat_is_lawful() -> None:
    """The arc's perforation (lawful, 2026-08-31): E4-E5 in part 0 is 6 over its apex 70, and no compass seat of that
    part does better."""
    inp = _piece(_subject(part=0, octave=3), apex=_PERFORATED_APEX, rows=_entry(0))
    assert register_breaches(inp, cx=example_a(), homes=_NO_HOMES) == []


def check_p1_a_perforating_subject_above_its_best_seat_is_unrecorded() -> None:
    """The perforation admits the best seat's excursion only: in part 1 (apex 60) E3-E4 is the best seat, 4 over;
    an octave higher, E4-E5, still in compass, is 16 over."""
    best = _piece(_subject(part=1, octave=2), apex=_PERFORATED_APEX, rows=_entry(1))
    assert register_breaches(best, cx=example_a(), homes=_NO_HOMES) == []
    found = register_breaches(_piece(_subject(part=1, octave=3), apex=_PERFORATED_APEX, rows=_entry(1)),
                              cx=example_a(), homes=_NO_HOMES)
    assert _facts(found) == [("P1", None, BreachStatus.UNRECORDED, 1)], found
    assert "16 above the planned apex 60" in found[0].detail


def check_p1_a_home_apex_part_above_its_apex_is_lawful_r6() -> None:
    """fugue4's home apex caps the arc's (planned_apex): a bass whose drawn home plus apex_above is 56 states E3-E4 --
    lawful since his R6 (2026-10-05: apex_above is a soft guide), so no breach."""
    cx: WeaveComplex = replace(example_a(), home_apex={2: 56})
    found = register_breaches(_piece(_subject(part=2, octave=2), rows=_entry(2)), cx=cx, homes=_NO_HOMES)
    assert [f for f in _facts(found) if f[0] == "P1"] == [], found


# --- P2 compass and veto on the body and the seam ------------------------------------------------------------------

_VETO: WeaveVeto = WeaveVeto(pairs=((0, 1),), fusion_max_bars=2, collision_max_beats=2, relations=load_pair_relations())


def _strike(bar_onset: Fraction) -> list[Note]:
    """Part 1 holds A4 through the bar; part 0 strikes A4 on its half bar (the strong-beat strike, T1d.2b)."""
    return [Note(pitch=69, onset=bar_onset, duration=Fraction(1), voice=1, degree=1, local_key="Am"),
            Note(pitch=72, onset=bar_onset, duration=Fraction(1, 2), voice=0, degree=3, local_key="Am"),
            Note(pitch=69, onset=bar_onset + Fraction(1, 2), duration=Fraction(1, 2), voice=0, degree=1, local_key="Am")]


def check_p2_a_veto_hit_inside_the_retrieved_close_is_skipped() -> None:
    inp = _piece(_strike(Fraction(1)))
    assert register_breaches(inp, cx=replace(example_a(), veto=_VETO), homes=_NO_HOMES) == []


def check_p2_a_veto_hit_in_the_body_is_unrecorded() -> None:
    found = register_breaches(_piece(_strike(Fraction(0))), cx=replace(example_a(), veto=_VETO), homes=_NO_HOMES)
    assert found and all((b.fact, b.member, b.status, b.bar) == ("P2", None, BreachStatus.UNRECORDED, 1)
                         for b in found), found


def check_p2_a_lift_above_the_compass_is_unrecorded() -> None:
    """A recorded LIFT is lawful only in compass: the bass lifted to 70 leaves its compass (36-67)."""
    base = _piece(_subject(part=2, octave=1), rows=_entry(2))
    assert register_breaches(base, cx=example_a(), homes=_NO_HOMES) == []
    lifted = moved(base.notes, 2, Fraction(0), pitch=70)
    lift = NoteEdit(2, Fraction(0), EditKind.LIFT, (40, Fraction(1, 4)), (70, Fraction(1, 4)))
    found = register_breaches(mutated(base, notes=lifted, edits=(lift,)), cx=example_a(), homes=_NO_HOMES)
    assert ("P2", None, BreachStatus.UNRECORDED, 2) in _facts(found), found


# --- P3 paced material on the pace grid ----------------------------------------------------------------------------

_PACED: WeaveComplex = replace(example_a(), pace={2: _E})


def _bass(onsets: list[Fraction], role: str) -> tuple[list[Note], dict]:
    notes = [Note(pitch=45, onset=o, duration=_S, voice=2, degree=1, local_key="Am") for o in onsets]
    return notes, {(2, o): role for o in onsets}


def check_p3_a_paced_cs_on_its_quavers_is_admitted() -> None:
    notes, roles = _bass([_E * i for i in range(4)], "CS1")
    assert register_breaches(_piece(notes, roles=roles), cx=_PACED, homes=_NO_HOMES) == []


def check_p3_a_pedal_semiquaver_in_a_cs_line_is_unrecorded() -> None:
    notes, roles = _bass([_E * i for i in range(3)] + [_E * 3 + _S], "CS1")
    found = register_breaches(_piece(notes, roles=roles), cx=_PACED, homes=_NO_HOMES)
    assert _facts(found) == [("P3", None, BreachStatus.UNRECORDED, 2)], found


def check_p3_the_pedal_subject_and_a_stamp_in_semiquavers_are_exempt() -> None:
    for role in ("S", "Sinv3", "stamp"):
        notes, roles = _bass([_S * i for i in range(4)], role)
        assert register_breaches(_piece(notes, roles=roles), cx=_PACED, homes=_NO_HOMES) == [], role


def check_p3_a_subject_cell_keeps_the_pace() -> None:
    """An episode's cell of the subject (``S[a:b]``) is not a full statement: it sounds on the pace."""
    notes, roles = _bass([_S * i for i in range(2)], "S[4:8]")
    found = register_breaches(_piece(notes, roles=roles), cx=_PACED, homes=_NO_HOMES)
    assert _facts(found) == [("P3", None, BreachStatus.UNRECORDED, 2)], found


# --- P4 drawn-home median (his R16) -----------------------------------------------------------------------------------

_MANUAL_II: PartHomes = PartHomes(homes=(PartHome(part=1, centre=64, half_width=5),))


def _manual_ii(pitches: list[int]) -> list[Note]:
    return [Note(pitch=p, onset=Fraction(i, 4), duration=Fraction(1, 4), voice=1, degree=1, local_key="Am")
            for i, p in enumerate(pitches)]


def check_p4_a_median_inside_the_window_is_admitted() -> None:
    assert register_breaches(_piece(_manual_ii([64, 66, 69, 70])), cx=example_a(), homes=_MANUAL_II) == []


def check_p4_manual_ii_median_71_against_a_drawn_59_69_is_unlawful() -> None:
    found = register_breaches(_piece(_manual_ii([71, 71, 72, 72])), cx=example_a(), homes=_MANUAL_II)
    assert [(b.fact, b.member, b.status) for b in found] == [
        ("P4", Deviation.HOME_MEDIAN_OUTSIDE, BreachStatus.UNLAWFUL)], found
    assert "59-69" in found[0].detail


def check_p4_reads_the_time_weighted_median_not_the_note_count() -> None:
    """MUST-REJECT: three short notes at home and one long one far above -- the note-count median is at home, the
    time-weighted median (the census's home measure) is not."""
    notes = [Note(pitch=p, onset=Fraction(i, 8), duration=Fraction(1, 8), voice=1, degree=1, local_key="Am")
             for i, p in enumerate([64, 64, 64])] + [
        Note(pitch=74, onset=Fraction(3, 8), duration=Fraction(2), voice=1, degree=1, local_key="Am")]
    found = register_breaches(_piece(notes), cx=example_a(), homes=_MANUAL_II)
    assert [b.member for b in found] == [Deviation.HOME_MEDIAN_OUTSIDE], found
