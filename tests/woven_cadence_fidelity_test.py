"""Tier A tests of the CADENCE fidelity family, C1-C3 (``checker.woven_cadence_fidelity``; spec S6 rows [17]-[19]).

A hand-laid four-part piece in C, 4/4, bar = one whole note: bars 1-3 a held chord; an interior PAC stamped in bar 4
(soprano part 0 and bass part 3 the stamp, the bass at its recorded -12 seat; parts 1 and 2 the chord support); the
final PAC over the close, bars 5-6 (body_bars 4, total_bars 6). Every pitch is laid here by hand; the "rendered"
cadences (``FidelityInput.cadences``) are hand-laid too, never the cadence stage's output (E008). Each must-reject
fixture is ONE mutation of ``piece()``.
"""
from dataclasses import replace
from fractions import Fraction as F

from checker.woven_cadence_fidelity import cadence_breaches
from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation import BodyNote, EditKind, NoteEdit, StampOwner
from common.domain_realisation_entry import Recorded, StampRealisation, WovenRecord
from common.testing.dto_builders import a_cadence_spec, a_pair, a_plan
from tests.woven_surface_fixture import fidelity_input, moved, without

Line = list[tuple[int, F, F]]   # (pitch, onset, duration)
SOPRANO: Line = [(74, F(3), F(1, 4)), (71, F(13, 4), F(1, 4)), (72, F(7, 2), F(3, 8))]
BASS_WRITTEN: Line = [(55, F(3), F(1, 2)), (60, F(7, 2), F(3, 8))]
SEAT: int = -12
SUPPORT: dict[int, Line] = {1: [(67, F(3), F(1, 2)), (64, F(7, 2), F(3, 8))],
                            2: [(59, F(3), F(1, 4)), (62, F(13, 4), F(1, 4)), (60, F(7, 2), F(3, 8))]}
FINAL: dict[int, Line] = {0: [(74, F(4), F(1)), (72, F(5), F(1))], 1: [(67, F(4), F(1)), (64, F(5), F(1))],
                          2: [(59, F(4), F(1)), (60, F(5), F(1))], 3: [(43, F(4), F(1)), (48, F(5), F(1))]}
BODY: dict[int, int] = {0: 76, 1: 67, 2: 60, 3: 48}


def notes_of(voice: int, line: Line, shift: int = 0) -> list[Note]:
    return [Note(pitch=p + shift, onset=t, duration=d, voice=voice, degree=1, local_key="C") for p, t, d in line]


def piece(*, soprano: Line = SOPRANO, bass: Line = BASS_WRITTEN, support: dict[int, Line] | None = None,
          rests: tuple[int, ...] = (), key: str = "C", cadence_type: str = "PAC", total_bars: int = 6,
          thirdless: bool = False) -> FidelityInput:
    """The faithful piece (module docstring), its stamp row complete."""
    support = SUPPORT if support is None else support
    stamp: list[Note] = notes_of(0, soprano) + notes_of(3, bass)
    sup: list[Note] = [n for v, line in support.items() for n in notes_of(v, line)]
    final: list[Note] = [n for v, line in FINAL.items() for n in notes_of(v, line)]
    body: list[Note] = [Note(pitch=p, onset=F(0), duration=F(3), voice=v, degree=1, local_key="C") for v, p in BODY.items()]
    sounding: list[Note] = body + notes_of(0, soprano) + notes_of(3, bass, SEAT) + sup + final
    interior = a_cadence_spec(bar=4, bars=1, local_key=key, cadence_type=cadence_type)
    plan = a_plan(voice_count=4, total_bars=total_bars, body_bars=4, cadences=[interior, a_cadence_spec(bar=6, bars=2)])
    recorded = (Recorded(Deviation.THIRDLESS_I, "the resolution sounds no third"),) if thirdless else ()
    row = StampRealisation(bar=4, seats=((0, 0), (3, SEAT)), rests=rests, deviations=recorded, support=tuple(
        BodyNote(voice=n.voice, onset=n.onset, pitch=n.pitch, duration=n.duration, degree=1, local_key=key,
                 role="dwell", ficta=0, owner=StampOwner(bar=4)) for n in sup))
    record = WovenRecord(entries=(), stamps=(row,), episodes=(), edits=(), spellings=(), body=())
    return fidelity_input(plan=plan, pair=a_pair(), notes=sorted(sounding, key=lambda n: (n.onset, n.voice)),
                          record=record, cadences={4: tuple(stamp), 6: tuple(final)})


def with_notes(inp: FidelityInput, notes: list[Note], edits: tuple[NoteEdit, ...] = ()) -> FidelityInput:
    return fidelity_input(plan=inp.plan, pair=inp.pair, notes=notes, record=inp.record, edits=edits,
                          cadences=dict(inp.cadences))


def with_row(inp: FidelityInput, **changes) -> FidelityInput:
    record = replace(inp.record, stamps=(replace(inp.record.stamps[0], **changes),))
    return fidelity_input(plan=inp.plan, pair=inp.pair, notes=inp.notes, record=record, cadences=dict(inp.cadences))


def of(inp: FidelityInput, fact: str) -> list[FidelityBreach]:
    return [b for b in cadence_breaches(inp) if b.fact == fact]


def only(inp: FidelityInput, fact: str) -> FidelityBreach:
    found: list[FidelityBreach] = of(inp, fact)
    assert len(found) == 1, [b.line for b in cadence_breaches(inp)]
    return found[0]


# --- the faithful piece -------------------------------------------------------------------------------------------

def check_faithful_piece_admitted() -> None:
    """A whole stamp at its recorded -12 seat, full V and I chords in the support, a whole final: no breach."""
    assert cadence_breaches(piece()) == []


# --- C1 interior_stamp_survives -----------------------------------------------------------------------------------

def check_c1_stamp_note_shortened_unrecorded() -> None:
    inp = piece()
    b = only(with_notes(inp, moved(inp.notes, 0, F(7, 2), duration=F(1, 4))), "C1")
    assert (b.status, b.member, b.part) == (BreachStatus.UNRECORDED, None, 0)


def check_c1_stamp_note_breath_short_recorded_lawful() -> None:
    inp = piece()
    edit = NoteEdit(0, F(7, 2), EditKind.BREATH_SHORT, (72, F(3, 8)), (72, F(1, 4)))
    assert of(with_notes(inp, moved(inp.notes, 0, F(7, 2), duration=F(1, 4)), (edit,)), "C1") == []


def check_c1_stamp_note_breath_delete_pending_r9() -> None:
    inp = piece()
    edit = NoteEdit(0, F(7, 2), EditKind.BREATH_DELETE, (72, F(3, 8)), None)
    b = only(with_notes(inp, without(inp.notes, 0, F(7, 2)), (edit,)), "C1")
    assert (b.status, b.member) == (BreachStatus.UNLAWFUL, Deviation.BREATH_DELETE)


def check_c1_stamp_bass_lifted_alone_unrecorded() -> None:
    inp = piece()
    b = only(with_notes(inp, moved(inp.notes, 3, F(3), pitch=55)), "C1")
    assert (b.status, b.member, b.part) == (BreachStatus.UNRECORDED, None, 3)


def check_c1_stamp_bass_lift_recorded_unlawful_r8() -> None:
    inp = piece()
    edit = NoteEdit(3, F(3), EditKind.LIFT, (43, F(1, 2)), (55, F(1, 2)))
    b = only(with_notes(inp, moved(inp.notes, 3, F(3), pitch=55), (edit,)), "C1")
    assert (b.status, b.member) == (BreachStatus.UNLAWFUL, Deviation.LIFT_THEMATIC)


def check_c1_stamp_clip_recorded_unlawful() -> None:
    inp = piece()
    edit = NoteEdit(3, F(3), EditKind.CLIP, (43, F(1, 2)), (43, F(1, 4)))
    b = only(with_notes(inp, moved(inp.notes, 3, F(3), duration=F(1, 4)), (edit,)), "C1")
    assert (b.status, b.member) == (BreachStatus.UNLAWFUL, Deviation.CLIP_THEMATIC)


def check_c1_part_at_another_octave_than_its_seat() -> None:
    inp = piece()
    lifted = [replace(n, pitch=n.pitch + 12) if n.voice == 3 and F(3) <= n.onset < F(4) else n for n in inp.notes]
    found = of(with_notes(inp, lifted), "C1")
    assert len(found) == 2 and all(b.status == BreachStatus.UNRECORDED and b.part == 3 for b in found)


def check_c1_seat_putting_soprano_under_bass() -> None:
    b = only(with_row(piece(), seats=((0, -36), (3, SEAT))), "C1")
    assert b.status == BreachStatus.UNRECORDED and "not above" in b.detail


def check_c1_seat_not_an_octave() -> None:
    assert "octave shift" in only(with_row(piece(), seats=((0, 0), (3, -7))), "C1").detail


def check_c1_stamp_row_missing() -> None:
    inp = piece()
    record = replace(inp.record, stamps=())
    b = only(fidelity_input(plan=inp.plan, pair=inp.pair, notes=inp.notes, record=record, cadences=dict(inp.cadences)),
             "C1")
    assert "0 stamp rows" in b.detail


# --- C2 stamp_chord_filled_by_type --------------------------------------------------------------------------------

def check_c2_v_without_leading_tone() -> None:
    soprano: Line = [(74, F(3), F(1, 2)), (72, F(7, 2), F(3, 8))]
    support = {1: SUPPORT[1], 2: [(62, F(3), F(1, 2)), (60, F(7, 2), F(3, 8))]}
    b = only(piece(soprano=soprano, support=support), "C2")
    assert (b.status, b.member) == (BreachStatus.UNRECORDED, None) and "nowhere" in b.detail


def check_c2_v_with_leading_tone_once_admitted() -> None:
    soprano: Line = [(74, F(3), F(1, 2)), (72, F(7, 2), F(3, 8))]
    support = {1: SUPPORT[1], 2: [(59, F(3), F(1, 2)), (60, F(7, 2), F(3, 8))]}
    assert of(piece(soprano=soprano, support=support), "C2") == []


def check_c2_doubled_leading_tone() -> None:
    support = {1: SUPPORT[1], 2: [(59, F(3), F(1, 2)), (60, F(7, 2), F(3, 8))]}   # held under the soprano's B
    b = only(piece(support=support), "C2")
    assert "twice" in b.detail


def check_c2_home_key_support_under_am_stamp() -> None:
    """An A minor stamp (B-A over E-A): the support's G natural at the V is no tone of E G# B (C major's dominant
    seventh's root, the home key's reading); G# is."""
    soprano: Line = [(71, F(3), F(1, 2)), (69, F(7, 2), F(3, 8))]
    bass: Line = [(52, F(3), F(1, 2)), (57, F(7, 2), F(3, 8))]
    good = {1: [(68, F(3), F(1, 2)), (64, F(7, 2), F(3, 8))], 2: [(59, F(3), F(1, 2)), (60, F(7, 2), F(3, 8))]}
    bad = {1: [(67, F(3), F(1, 2)), (64, F(7, 2), F(3, 8))], 2: good[2]}
    tones = [b for b in of(piece(soprano=soprano, bass=bass, support=bad, key="Am"), "C2") if "no tone" in b.detail]
    assert len(tones) == 1 and tones[0].part == 1
    assert of(piece(soprano=soprano, bass=bass, support=good, key="Am"), "C2") == []


def check_c2_dc_support_sounding_i() -> None:
    """A DC (G -> A in the bass): the support's G at the arrival is no tone of vi (A C E)."""
    bass: Line = [(55, F(3), F(1, 2)), (57, F(7, 2), F(3, 8))]
    good = {1: SUPPORT[1], 2: SUPPORT[2][:2] + [(60, F(7, 2), F(3, 8))]}
    bad = {1: SUPPORT[1], 2: SUPPORT[2][:2] + [(55, F(7, 2), F(3, 8))]}
    found = of(piece(cadence_type="DC", bass=bass, support=bad), "C2")
    assert len(found) == 1 and found[0].part == 2 and "no tone" in found[0].detail
    assert of(piece(cadence_type="DC", bass=bass, support=good), "C2") == []


def check_c2_recorded_support_rest_pending_and_thirdless_unlawful_r7() -> None:
    support = {2: SUPPORT[2]}
    found = of(piece(support=support, rests=(1,), thirdless=True), "C2")
    assert {(b.member, b.status) for b in found} == {(Deviation.SUPPORT_REST, BreachStatus.PENDING),
                                                      (Deviation.THIRDLESS_I, BreachStatus.UNLAWFUL)}


def check_c2_a_thirdless_resolution_unrecorded() -> None:
    """The same resolution with no THIRDLESS_I on its stamp row: the missing third is unrecorded."""
    found = of(piece(support={2: SUPPORT[2]}, rests=(1,)), "C2")
    assert (None, BreachStatus.UNRECORDED) in {(b.member, b.status) for b in found}


def check_c2_unrecorded_rest() -> None:
    found = of(piece(support={2: SUPPORT[2]}), "C2")
    assert {(b.member, b.status) for b in found} == {(None, BreachStatus.UNRECORDED)}
    assert any("rests" in b.detail and b.part == 1 for b in found) and any("third" in b.detail for b in found)


def check_c2_recorded_rest_that_sounds() -> None:
    b = only(with_row(piece(), rests=(1,)), "C2")
    assert (b.member, b.part) == (None, 1) and "sounds" in b.detail


def check_c2_support_note_unrecorded() -> None:
    inp = piece()
    b = only(with_row(inp, support=inp.record.stamps[0].support[1:]), "C2")
    assert b.status == BreachStatus.UNRECORDED and "no support row records" in b.detail


def check_c2_support_lift_recorded_lawful() -> None:
    inp = piece()
    edit = NoteEdit(1, F(3), EditKind.LIFT, (67, F(1, 2)), (79, F(1, 2)))
    assert of(with_notes(inp, moved(inp.notes, 1, F(3), pitch=79), (edit,)), "C2") == []


def check_c2_support_breath_delete_pending_r9() -> None:
    inp = piece()
    edit = NoteEdit(1, F(7, 2), EditKind.BREATH_DELETE, (64, F(3, 8)), None)
    found = of(with_notes(inp, without(inp.notes, 1, F(7, 2)), (edit,)), "C2")
    assert (found[0].member, found[0].status) == (Deviation.BREATH_DELETE, BreachStatus.UNLAWFUL)


def check_c2_support_fragen_cut_pending_r20() -> None:
    inp = piece()
    edit = NoteEdit(1, F(3), EditKind.FRAGEN_CUT, (67, F(1, 2)), (67, F(1, 4)))
    b = only(with_notes(inp, moved(inp.notes, 1, F(3), duration=F(1, 4)), (edit,)), "C2")
    assert (b.member, b.status) == (Deviation.FRAGEN_CUT, BreachStatus.PENDING)


# --- C3 final_fills_close -----------------------------------------------------------------------------------------

def check_c3_final_note_missing() -> None:
    inp = piece()
    b = only(with_notes(inp, without(inp.notes, 1, F(5))), "C3")
    assert (b.status, b.part) == (BreachStatus.UNRECORDED, 1)


def check_c3_body_note_runs_into_close() -> None:
    inp = piece()
    b = only(with_notes(inp, moved(inp.notes, 1, F(0), duration=F(9, 2))), "C3")
    assert "runs over the close line" in b.detail


def check_c3_body_note_ending_at_the_line_admitted() -> None:
    inp = piece()
    assert of(with_notes(inp, moved(inp.notes, 0, F(0), duration=F(4))), "C3") == []


def check_c3_figure_attacking_in_close() -> None:
    inp = piece()
    extra = Note(pitch=65, onset=F(9, 2), duration=F(1, 8), voice=1, degree=4, local_key="C")
    b = only(with_notes(inp, list(inp.notes) + [extra]), "C3")
    assert "not the final" in b.detail


def check_c3_interior_cadence_rendered_twice() -> None:
    inp = piece()
    again = Note(pitch=55, onset=F(3), duration=F(1, 2), voice=3, degree=5, local_key="C")
    b = only(with_notes(inp, list(inp.notes) + [again]), "C3")
    assert "rendered twice" in b.detail and b.bar == 4


def check_c3_last_note_off_short_of_the_end() -> None:
    b = only(piece(total_bars=7), "C3")
    assert "last note-off" in b.detail


def check_c3_final_at_one_octave_seat_per_part_admitted() -> None:
    inp = piece()
    up = [replace(n, pitch=n.pitch + 12) if n.voice == 0 and n.onset >= F(4) else n for n in inp.notes]
    assert of(with_notes(inp, up), "C3") == []


def check_c3_final_part_split_across_seats() -> None:
    inp = piece()
    b = only(with_notes(inp, moved(inp.notes, 0, F(5), pitch=84)), "C3")
    assert b.part == 0
