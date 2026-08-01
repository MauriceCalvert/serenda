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
from corpus.tools.canonical.canonical_quantise import movement_metre, quantise_all
from corpus.tools.canonical.quantise_duration import recover_final, recover_interior
from corpus.tools.canonical.quantise_gate import IRREGULAR, GateModel
from corpus.tools.canonical.quantise_grid import COARSE, FINE, OFF, onset_grid_fit
from corpus.tools.canonical.quantise_notated import NOTATED_SET, nearest_notated
from corpus.tools.canonical.quantise_rebar import bar_and_beat, build_metre_map

_PPQ = 480
# The gate model itself is tested in canonical_gate_test; here it is a fixture input.
_IRREGULAR_MODEL = GateModel(delta=0, valid=False, constant=IRREGULAR)


def _valid(delta: int, *, constant: int = 0) -> GateModel:
    """A source whose articulation constant means something (quantise_gate)."""
    return GateModel(delta=delta, valid=True, constant=constant)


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
    """Ticks are exact, so nothing is ever snapped (POP section 4a)."""
    conn = load_fixture(tmp_path, tracks=[[
        on(60, t=7), off(60, t=113), on(62, t=3), off(62, t=477)]], ppq=_PPQ)
    rows = _quantised(conn)
    assert all(r[1] == r[2] for r in rows)
    # 7/(4*ppq), NOT 0.0 -- and this line is why #0225 half-landed (#0225). It used to
    # assert 0.0, on the reasoning that "the movement's own first onset IS its zero", which
    # is the pre-#0225 rule stated as intended behaviour. Offsets are still MOVEMENT-relative
    # (E2); the zero is the movement's NOTATED start, and this fixture states no time
    # signature, so its window opens at tick 0 and the 7 ticks before the first note are
    # real. A test that pins the old anchor keeps the old anchor alive.
    assert rows[0][1] == pytest.approx(7 / (_PPQ * 4.0))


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


def check_metre_change_rebars_from_the_change_point() -> None:
    changes = ((Fraction(0), 3, 8), (Fraction(3, 8) * 2, 4, 4))
    metre = build_metre_map(changes=changes)
    assert metre.usable
    assert bar_and_beat(offset=Fraction(0), metre=metre) == (1, 1)
    assert bar_and_beat(offset=Fraction(3, 8), metre=metre) == (2, 1)
    assert bar_and_beat(offset=Fraction(3, 4), metre=metre) == (3, 1)
    assert bar_and_beat(offset=Fraction(1), metre=metre) == (3, 2)


def _leading_rest(tmp_path, *, rest_ticks: int):
    """4/4 from tick 0, first note delayed by `rest_ticks`: a movement opening on a rest."""
    return load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60, t=rest_ticks), off(60, t=_PPQ),
        on(62), off(62, t=_PPQ)]], ppq=_PPQ)


def check_a_leading_rest_does_not_rotate_the_stamped_grid(tmp_path) -> None:
    """END TO END, and the check #0225's fix did not ship (#0225).

    Its seven checks exercised the pure `notated_origin`, which was correct; nothing
    asserted that quantise USED it, and `_quantise_movement` kept a `min(onset_tick)`
    anchor of its own. That rotated 443 of 1242 metred movements in the built corpus, so
    the suite stayed green while the defect shipped. This check reads the STAMPED columns.
    """
    rest = _PPQ // 2                                   # a quaver of silence before bar 1
    rows = _quantised(_leading_rest(tmp_path, rest_ticks=rest))
    onset, raw_offset, offset, _dur, bar, beat, _doubt = rows[0]
    assert onset == rest
    assert raw_offset == pytest.approx(rest / (_PPQ * 4.0))     # 0.125, not 0.0
    assert offset == pytest.approx(rest / (_PPQ * 4.0))
    assert (bar, beat) == (1, 1.5)                              # beat 1.5, not beat 1
    # The fixture must keep DISCRIMINATING: were the first onset the origin, rawOffset
    # would be 0 and the beat 1, so a fixture that stopped separating the two anchors
    # would pass this vacuously.
    assert raw_offset != 0.0, (
        "fixture no longer separates the notated origin from the first onset")


def check_a_downbeat_opening_movement_is_unaffected(tmp_path) -> None:
    """The negative: where the two anchors coincide the fix changes nothing, so it cannot
    be a regression where there was no bug."""
    rows = _quantised(_leading_rest(tmp_path, rest_ticks=0))
    assert rows[0][1] == pytest.approx(0.0)
    assert (rows[0][4], rows[0][5]) == (1, 1.0)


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
    metre = movement_metre(conn, movement_id=1, ppq=_PPQ)
    assert not metre.usable and "mid-bar" in metre.reason
    assert [r[4] for r in _quantised(conn)] == [None]


def check_metre_starting_after_tick_zero_is_unusable(tmp_path) -> None:
    """A time signature that arrives after the music has started buys the movement no
    metre, and therefore no bars.

    WHERE the refusal happens moved with E13/E17, and the reason moved with it. Metre is
    a MOVEMENT fact decided in the single load pass, so a signature that is not in force
    at the movement's start never reaches `tMovement.time_num` at all -- the read then
    finds no metre rather than finding one and rejecting its position. The contract
    checked here is the one that matters and is unchanged: unusable, and NULL bars
    rather than an invented 4/4."""
    conn = load_fixture(tmp_path, tracks=[[
        on(60), off(60, t=_PPQ),
        mido.MetaMessage("time_signature", numerator=4, denominator=4)]], ppq=_PPQ)
    metre = movement_metre(conn, movement_id=1, ppq=_PPQ)
    assert not metre.usable and "no time signature" in metre.reason
    assert [r[4] for r in _quantised(conn)] == [None]


def check_same_tick_metre_conflict_resolves_last_in_file_order(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=4),
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=_PPQ * 4)]], ppq=_PPQ)
    metre = movement_metre(conn, movement_id=1, ppq=_PPQ)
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
