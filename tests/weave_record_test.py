"""The weave's side of the realisation record (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S4; ``weave.weave_record``,
``weave.weave_record_entry``): owners from the accepted coordinate, the presence rests' and later stages' edits, and
one entry row recording exactly the measured deltas from the plan. Each row type ships the input it must refuse."""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from common.domain_deviation import Deviation
from common.domain_presence import PresenceRest
from common.domain_realisation import EditKind, EntryOwner, FreeOwner, MarchOwner, NoteEdit, StampOwner
from weave.weave_complex import example_a
from weave.weave_note import Placed
from weave.weave_record import owned, silence_edits, stage_edits, stamp_row
from weave.weave_record_entry import entry_row
from weave.weave_presence import silenced
from weave.weaver_station import StrettoCoord

_Q: Fraction = Fraction(1, 4)
_CX = example_a()
_N: int = len(_CX.lines[0].durations)


def _p(onset: Fraction, voice: int = 0, role: str = "S", pitch: int = 60, duration: Fraction = _Q) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, role=role, prov="fixture",
                  local_key="C")


def _entry(treatment: str = "statement", delay: Fraction | None = None,
           key_windows: tuple = ()) -> EntrySpec:
    return EntrySpec(bar=5, local_key="C", lead_voice=0, treatment=treatment, register={}, delay=delay, entry_bars=1,
                     octaves={}, key_windows=key_windows)


# --- owners --------------------------------------------------------------------------------------------------------

def check_each_coordinate_owns_its_notes() -> None:
    block = [_p(Fraction(2)), _p(Fraction(2), voice=1, role="dwell")]
    assert {p.owner for p in owned(block, ("stmt", 0, (0, 1), (), ()), bar=5, block=block)} == {
        EntryOwner(bar=5), FreeOwner(bar=5)}
    assert {p.owner for p in owned(block, StrettoCoord("stretto", 0, _Q, 0, 1), bar=5, block=block)} == {
        EntryOwner(bar=5)}, "a stretto's held part is the stretto's own dwell, never a free part"
    assert {p.owner for p in owned(block, ("march", "m0", "m1", -1), bar=5, block=block)} == {MarchOwner(Fraction(2))}
    assert {p.owner for p in owned(block, ("stamp", 8, 0), bar=5, block=block)} == {StampOwner(bar=8)}


# --- edits ---------------------------------------------------------------------------------------------------------

def check_the_presence_rest_edits_are_read_off_the_block() -> None:
    block = [_p(Fraction(0), role="CS1", duration=Fraction(1, 2)), _p(Fraction(1, 2), role="CS1"),
             _p(Fraction(0), voice=1)]
    heard = silenced(block=block, rests=(PresenceRest(part=0, start=Fraction(1, 4), end=Fraction(1), cause="entry"),))
    got = {(e.voice, e.onset): e.kind for e in silence_edits(block, heard, None)}
    assert got == {(0, Fraction(0)): EditKind.SILENCE_CUT, (0, Fraction(1, 2)): EditKind.SILENCE_DROP}


def check_a_stage_edit_names_each_changed_note() -> None:
    before = [_p(Fraction(0), pitch=35), _p(Fraction(1, 4))]
    after = [replace(before[0], pitch=47), before[1]]
    assert stage_edits(before, after, EditKind.LIFT) == (
        NoteEdit(0, Fraction(0), EditKind.LIFT, (35, _Q), (47, _Q)),)


def check_a_stage_that_moves_an_onset_is_refused() -> None:
    before = [_p(Fraction(0)), _p(Fraction(1, 4))]
    with pytest.raises(AssertionError, match="moved an onset"):
        stage_edits(before, [before[0], replace(before[1], onset=Fraction(3, 8))], EditKind.CLIP)


def check_an_edit_that_deletes_by_a_kind_that_keeps_is_refused() -> None:
    with pytest.raises(AssertionError, match="keeps its note"):
        NoteEdit(0, Fraction(0), EditKind.CLIP, (60, _Q), None)


# --- entry rows ----------------------------------------------------------------------------------------------------

def _members(row) -> set[Deviation]:
    return {r.member for r in row.deviations}


def check_a_faithful_statement_records_no_deviation() -> None:
    row = entry_row(("stmt", 0, (0, 1, 2), (), ()), entry=_entry(), heard=[_p(Fraction(4))], want=0, cx=_CX)
    assert row.kind == "statement" and row.level == 0 and not row.deviations


def check_a_substituted_device_and_level_are_recorded() -> None:
    row = entry_row(("stmt", 1, (0, 1, 2), (), ()), entry=_entry("inversion"), heard=[_p(Fraction(4))], want=0, cx=_CX)
    assert _members(row) == {Deviation.DEVICE_SUBSTITUTED, Deviation.LEVEL_SUBSTITUTED}


def check_a_rechosen_delay_and_a_short_follower_are_recorded() -> None:
    heard = [_p(Fraction(4))] + [_p(Fraction(4) + _Q + i * _Q, voice=1) for i in range(_N - 1)]
    row = entry_row(StrettoCoord("stretto", 0, _Q, 0, 1), entry=_entry("stretto", delay=Fraction(3, 8)),
                    heard=heard, want=0, cx=_CX)
    assert row.kept == _N - 1 and _members(row) == {Deviation.DELAY_RECHOSEN, Deviation.HEAD_STRETTO}


def check_a_whole_follower_at_the_planned_delay_records_nothing() -> None:
    heard = [_p(Fraction(4))] + [_p(Fraction(4) + _Q + i * _Q, voice=1) for i in range(_N)]
    row = entry_row(StrettoCoord("stretto", 0, _Q, 0, 1), entry=_entry("stretto", delay=_Q), heard=heard, want=0,
                    cx=_CX)
    assert row.kept == _N and not row.deviations


def check_a_tonal_plan_stated_real_is_recorded_on_the_exposition_only() -> None:
    windows = ((Fraction(0), "C"), (Fraction(1, 8), "G"))
    exposition = entry_row(("exp", 1, ()), entry=_entry(key_windows=windows), heard=[_p(Fraction(4))], want=0, cx=_CX)
    assert _members(exposition) == {Deviation.TONAL_HEAD_REAL}
    later = entry_row(("stmt", 0, (0, 1, 2), (), ()), entry=_entry(key_windows=windows), heard=[_p(Fraction(4))],
                      want=0, cx=_CX)
    assert not later.deviations


def check_a_woven_inversion_records_its_uncertified_counter_line() -> None:
    """Every woven inversion is seated against the plain countersubjects, never inversion_counter's line (R22)."""
    row = entry_row(("inv", 0, 3, (0, 1, 2), ()), entry=_entry("inversion"), heard=[_p(Fraction(4))], want=0, cx=_CX)
    assert row.kind == "inversion" and row.axis == 3 and _members(row) == {Deviation.INVERSION_UNCERTIFIED}


def check_a_free_part_resting_a_half_bar_records_it() -> None:
    """A four-part statement's FREE part sounding only its first half bar (weave_free's lawful rest) is FREE_REST."""
    heard = [_p(Fraction(4)), _p(Fraction(4), voice=2, role="dwell", duration=Fraction(1, 2))]
    row = entry_row(("stmt", 0, (0, 1, -1), (), ()), entry=_entry(), heard=heard, want=0, cx=_CX)
    assert _members(row) == {Deviation.FREE_REST}
    whole = [_p(Fraction(4)), _p(Fraction(4), voice=2, role="dwell", duration=Fraction(1))]
    assert not entry_row(("stmt", 0, (0, 1, -1), (), ()), entry=_entry(), heard=whole, want=0, cx=_CX).deviations


def _stamp_heard(upper: int) -> tuple:
    """A one-bar C stamp: the bass G2 -> C3 (V - I), the upper part D4 -> *upper* at the arrival."""
    from common.domain import Note
    from weave.weave_stamp import woven_stamp
    half = Fraction(1, 2)
    notes = [Note(pitch=43, onset=Fraction(0), duration=half, voice=1, degree=5, local_key="C"),
             Note(pitch=48, onset=half, duration=half, voice=1, degree=1, local_key="C"),
             Note(pitch=62, onset=Fraction(0), duration=half, voice=0, degree=2, local_key="C"),
             Note(pitch=upper, onset=half, duration=half, voice=0, degree=1, local_key="C")]
    stamp = woven_stamp(bar=1, bars=1, notes=notes, metre=(4, 4), key="C")
    return stamp, list(stamp.notes)


def check_a_stamp_resolving_without_its_third_records_it() -> None:
    stamp, heard = _stamp_heard(upper=60)                                   # C4 over C3: no E
    row = stamp_row(("stamp", 1, 0), heard, (stamp,), (0, 1))
    assert [r.member for r in row.deviations] == [Deviation.THIRDLESS_I]


def check_a_stamp_resolving_with_its_third_records_nothing() -> None:
    stamp, heard = _stamp_heard(upper=64)                                   # E4 over C3
    assert stamp_row(("stamp", 1, 0), heard, (stamp,), (0, 1)).deviations == ()
