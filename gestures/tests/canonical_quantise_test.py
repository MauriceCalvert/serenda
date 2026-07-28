"""Phase 4 -- grid recognition, IOI durations, F1/F2 finals, segment-aware rebar.

The load-bearing reject is the one the requantisation project cost half its premise
to learn: `release_tick - onset_tick` is a GATE TIME, not notation. Several checks
below construct a gated stream whose gate reads as a different notated value than the
music, and pin that Duration follows the IOI.
"""
from __future__ import annotations

from fractions import Fraction

import mido
import pytest

from canonical_fixture import RAN_AT, load_fixture, off, on
from tools.canonical.canonical_quantise import quantise_all, source_metre
from tools.canonical.quantise_duration import (modal_shortfall, recover_final,
                                               recover_interior, shortfall_model,
                                               source_gate_constant)
from tools.canonical.quantise_grid import COARSE, FINE, OFF, onset_grid_fit
from tools.canonical.quantise_notated import NOTATED_SET, nearest_notated
from tools.canonical.quantise_rebar import bar_and_beat, build_metre_map

_PPQ = 480


def _quantised(conn):
    quantise_all(conn, ran_at=RAN_AT)
    return conn.execute(
        "SELECT onset_tick, rawOffset, Offset, Duration, bar, beat, durationDoubt "
        "FROM tNote ORDER BY ID").fetchall()


def check_binary_onsets_fit_the_coarse_grid() -> None:
    for tick in (0, 120, 240, 480, 960, 1920):
        assert onset_grid_fit(onset_tick=tick, ppq=_PPQ) == COARSE


def check_every_onset_is_coarse_when_ppq_divides_960() -> None:
    """The structural fact the column must be read with: at ppq 480 one tick is
    2/3840 of a whole note, so nothing CAN be off-grid (see quantise_grid's
    docstring). The old build's flagging of such files measured its own floats."""
    for tick in range(1, 40):
        assert onset_grid_fit(onset_tick=tick, ppq=_PPQ) == COARSE


def check_finer_ppq_separates_the_two_grids() -> None:
    # ppq 1440: one tick = 1/5760 whole. 3840 does not divide it; 23040 does.
    assert onset_grid_fit(onset_tick=1, ppq=1440) == FINE
    assert onset_grid_fit(onset_tick=3, ppq=1440) == COARSE


def check_off_grid_onset_is_flagged_not_moved() -> None:
    # ppq 1024: one tick = 1/4096 whole, which neither grid represents. A tick of 8
    # is 1/512 (fine: 23040/512 = 45); only multiples of 16 reach the coarse grid
    # (16/4096 = 1/256).
    assert onset_grid_fit(onset_tick=1, ppq=1024) == OFF
    assert onset_grid_fit(onset_tick=8, ppq=1024) == FINE
    assert onset_grid_fit(onset_tick=16, ppq=1024) == COARSE


def check_offset_always_equals_rawoffset(tmp_path) -> None:
    """Ticks are exact, so nothing is ever snapped (design S4a)."""
    conn = load_fixture(tmp_path, tracks=[[
        on(60, t=7), off(60, t=113), on(62, t=3), off(62, t=477)]], ppq=_PPQ)
    rows = _quantised(conn)
    assert all(r[1] == r[2] for r in rows)
    assert rows[0][1] == 7 / (4 * _PPQ)


def check_duration_comes_from_the_ioi_not_the_gate(tmp_path) -> None:
    """Four 1/16 notes gated at 11/192 of a whole note: the gate reads as a
    shorter value, the IOI is the truth."""
    gate = _PPQ * 11 // 48                       # 11/192 whole notes in ticks
    step = _PPQ // 4                             # a 1/16 at 480 ppq
    track = []
    for i in range(4):
        track.append(on(60 + i, t=0 if i == 0 else step - gate))
        track.append(off(60 + i, t=gate))
    conn = load_fixture(tmp_path, tracks=[track], ppq=_PPQ)
    rows = _quantised(conn)
    assert [r[3] for r in rows[:3]] == [0.0625, 0.0625, 0.0625]
    assert all(r[6] == 0 for r in rows[:3])


def check_rest_branch_uses_a_notated_value_under_the_ioi() -> None:
    # gate says a 1/8, the IOI is a 1/4: an 1/8 rest follows.
    rec = recover_interior(ioi=_PPQ, gate=_PPQ // 2, delta=0, ppq=_PPQ)
    assert rec.duration == Fraction(1, 8)
    assert rec.duration in NOTATED_SET and rec.doubt == 0


def check_fill_branch_is_never_doubtful() -> None:
    rec = recover_interior(ioi=_PPQ, gate=_PPQ - 3, delta=3, ppq=_PPQ)
    assert rec.duration == Fraction(1, 4) and rec.doubt == 0


def check_final_note_at_the_source_end_uses_the_raw_gate() -> None:
    """F1: sequencers do not gate the final note (measured ratio 1.0000)."""
    rec = recover_final(gate=_PPQ * 2, delta=17, ppq=_PPQ, is_source_final=True,
                        cap_ticks=_PPQ * 2)
    assert rec.duration == Fraction(1, 2) and rec.doubt == 0


def check_voice_that_drops_out_early_is_capped() -> None:
    """F2: the rest rule, capped at what is left of the source."""
    rec = recover_final(gate=_PPQ // 2, delta=0, ppq=_PPQ, is_source_final=False,
                        cap_ticks=_PPQ)
    assert rec.duration <= Fraction(1, 4)


def check_an_f2_cap_shorter_than_the_gate_is_refused() -> None:
    """REJECT: end_of_sound is the max over onset+gate, so the cap can never be
    shorter than this note's own gate. Silently taking the larger would hide a
    caller bug behind a plausible number."""
    with pytest.raises(AssertionError, match="shorter than the note's own gate"):
        recover_final(gate=_PPQ * 8, delta=0, ppq=_PPQ, is_source_final=False,
                      cap_ticks=_PPQ)


def check_modal_shortfall_prefers_the_smaller_on_a_tie() -> None:
    assert modal_shortfall((5, 5, 9, 9, 12)) == 5
    assert modal_shortfall(()) == 0


def check_modal_shortfall_tie_is_by_magnitude_not_sign() -> None:
    """REJECT: taking the most negative value would pick the overlapping reading
    over the conservative one, contradicting the tie rule's own rationale."""
    assert modal_shortfall((-9, -9, 4, 4)) == 4


def check_a_negative_modal_shortfall_disables_the_shortfall_model() -> None:
    """27 sources have overlapping gates (BWV777: -60 ticks at ppq 240). Subtracting
    a negative constant would shorten every recovered duration there."""
    assert shortfall_model(-60) == 0
    assert shortfall_model(17) == 17
    rec = recover_interior(ioi=_PPQ, gate=_PPQ // 2, delta=-60, ppq=_PPQ)
    assert rec.duration == Fraction(1, 8)          # the gate, not gate-60
    assert rec.duration in NOTATED_SET


def check_gate_constant_of_an_overlapping_source_is_not_reported_as_none() -> None:
    """0 means 'no shortfall'. A negative modal shortfall is a real regime, and
    reporting it as 0 would claim the cleanest possible gate."""
    overlap = -(4 * _PPQ // 192)
    assert source_gate_constant(shortfalls=(overlap,) * 3, ppq=_PPQ) == 192


def check_a_held_note_truncated_to_the_ioi_is_marked_doubtful() -> None:
    """Until voice separation lands, a sustained note shares a stream with the line
    moving above it, so its IOI is not its value. The duration is a truncation and
    durationDoubt is what says so (measured: 3.35% of interior notes)."""
    held = recover_interior(ioi=_PPQ // 4, gate=_PPQ * 2, delta=0, ppq=_PPQ)
    assert held.duration == Fraction(1, 16) and held.doubt == 1
    clean = recover_interior(ioi=_PPQ, gate=_PPQ, delta=0, ppq=_PPQ)
    assert clean.duration == Fraction(1, 4) and clean.doubt == 0


def check_a_hair_of_gate_overshoot_is_not_called_held() -> None:
    barely = recover_interior(ioi=_PPQ, gate=_PPQ + _PPQ // 16, delta=0, ppq=_PPQ)
    assert barely.duration == Fraction(1, 4) and barely.doubt == 0


def check_gate_constant_is_the_shortfall_denominator() -> None:
    shortfall = 4 * _PPQ // 192                  # 1/192 of a whole note
    assert source_gate_constant(shortfalls=(shortfall,) * 3, ppq=_PPQ) == 192
    assert source_gate_constant(shortfalls=(0, 0), ppq=_PPQ) == 0


def check_nearest_notated_admits_no_double_dots() -> None:
    double_dotted = Fraction(7, 16)              # a double-dotted 1/4
    assert double_dotted not in NOTATED_SET
    assert nearest_notated(double_dotted) in NOTATED_SET


def check_metre_change_rebars_from_the_change_point() -> None:
    changes = ((Fraction(0), 3, 8), (Fraction(3, 8) * 2, 4, 4))
    metre = build_metre_map(changes=changes)
    assert metre.usable
    assert bar_and_beat(offset=Fraction(0), metre=metre) == (1, 1)
    assert bar_and_beat(offset=Fraction(3, 8), metre=metre) == (2, 1)
    assert bar_and_beat(offset=Fraction(3, 4), metre=metre) == (3, 1)
    assert bar_and_beat(offset=Fraction(1), metre=metre) == (3, 2)


def check_a_source_without_a_time_signature_writes_no_bar(tmp_path) -> None:
    """REJECT the old `(4,4)` default: no metre means NULL, not an invented one."""
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=480)]], ppq=_PPQ)
    rows = _quantised(conn)
    assert [r[4] for r in rows] == [None]
    assert [r[5] for r in rows] == [None]


def check_a_mid_bar_metre_change_writes_no_bar_at_all(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=_PPQ),
        mido.MetaMessage("time_signature", numerator=3, denominator=4)]], ppq=_PPQ)
    metre = source_metre(conn, source_id=1, ppq=_PPQ)
    assert not metre.usable and "mid-bar" in metre.reason
    assert [r[4] for r in _quantised(conn)] == [None]


def check_metre_starting_after_tick_zero_is_unusable(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), off(60, t=_PPQ),
        mido.MetaMessage("time_signature", numerator=4, denominator=4)]], ppq=_PPQ)
    metre = source_metre(conn, source_id=1, ppq=_PPQ)
    assert not metre.usable and "not 0" in metre.reason


def check_same_tick_metre_conflict_resolves_last_in_file_order(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=4),
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=_PPQ * 4)]], ppq=_PPQ)
    metre = source_metre(conn, source_id=1, ppq=_PPQ)
    assert (metre.segments[0].num, metre.segments[0].den) == (4, 4)


def check_bars_and_beats_are_one_based_in_denominator_units(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=4),
        on(60), off(60, t=_PPQ), on(62), off(62, t=_PPQ),
        on(64), off(64, t=_PPQ), on(65), off(65, t=_PPQ)]], ppq=_PPQ)
    rows = _quantised(conn)
    assert [(r[4], r[5]) for r in rows] == [(1, 1.0), (1, 2.0), (1, 3.0), (2, 1.0)]


def check_quantise_is_deterministic(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=311), on(62, t=17), off(62, t=480)]], ppq=_PPQ)
    first = _quantised(conn)
    second = _quantised(conn)
    assert first == second
