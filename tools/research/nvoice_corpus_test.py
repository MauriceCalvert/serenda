"""tools/research/nvoice_corpus: the shared N-voice population, stream-trust and bar-role module.

Falsifiers first (E007): every loader and validator here is shown REJECTING a malformed input or a
stream that is not one voice. No corpus: selection is exercised against an in-memory SQLite carrying
only the columns the module queries, with hand-built voices whose faults are known.
"""
from __future__ import annotations

import json
import math
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_corpus as nc  # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
_SCHEMA = """
CREATE TABLE tFile (ID INTEGER PRIMARY KEY, ppq INTEGER);
CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, file INTEGER, time_num INTEGER, time_den INTEGER, genre TEXT,
                        origin_tick INTEGER NOT NULL DEFAULT 0);
CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INTEGER, ordinal INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INTEGER, midiNote INTEGER, onset_tick INTEGER,
                    release_tick INTEGER, Offset REAL, bar INTEGER);
CREATE TABLE tNoteJunk (note INTEGER);
CREATE TABLE tMovementMetre (movement INTEGER, at_tick INTEGER, num INTEGER, den INTEGER);
CREATE TABLE tWork (ID INTEGER PRIMARY KEY, scoring TEXT);
CREATE TABLE vMovement (ID INTEGER, catalog TEXT, catalog_number TEXT, ordinal INTEGER, genre TEXT,
                        section TEXT, work INTEGER, actuators INTEGER, time_num INTEGER, time_den INTEGER);
CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY, pass TEXT, version TEXT, ran_at TEXT);
"""


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    return conn


def _add(conn: sqlite3.Connection, mid: int, key: nc.MovementKey, voices: list[list[tuple[float, float, int]]],
         *, metre: tuple[int, int] = (4, 4), genre: str = "prelude", section: str = "keyboard",
         bar_shift: int = 0) -> None:
    """One movement: each voice is (offset, gate, pitch) in whole notes, one actuator per voice.

    `bar_shift` rotates the STORED bar column away from the geometry's own bar index -- what a mis-anchored
    anacrusis would look like in the corpus -- so the bar-clock check has an input it must reject."""
    bar_len = metre[0] / metre[1]
    conn.execute("INSERT INTO tFile VALUES (?, ?)", (mid, _PPQ))
    conn.execute("INSERT INTO tWork VALUES (?, ?)", (mid, "Keyboard"))
    conn.execute("INSERT INTO tMovement (ID, file, time_num, time_den, genre) VALUES (?, ?, ?, ?, ?)",
                 (mid, mid, metre[0], metre[1], genre))
    conn.execute("INSERT INTO vMovement (ID, catalog, catalog_number, ordinal, genre, section, work, actuators, "
                 "time_num, time_den) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (mid, key.catalog, key.number, key.ordinal, genre, section, mid, len(voices), metre[0], metre[1]))
    for ordinal, notes in enumerate(voices, start=1):
        actuator = mid * 100 + ordinal
        conn.execute("INSERT INTO tActuator VALUES (?, ?, ?)", (actuator, mid, ordinal))
        for off, gate, pitch in notes:
            onset = round(off * _WHOLE)
            conn.execute("INSERT INTO tNote (actuator, midiNote, onset_tick, release_tick, Offset, bar) "
                         "VALUES (?, ?, ?, ?, ?, ?)",
                         (actuator, pitch, onset, onset + round(gate * _WHOLE), off,
                          math.floor(off / bar_len + 1e-9) + 1 + bar_shift))


def _run(bars: int, base: int, step: float = 1 / 16, per_bar: int = 16, span: int = 8) -> list[tuple[float, float, int]]:
    return [(b + i * step, step, base + i % span) for b in range(bars) for i in range(per_bar)]


def _clean_pair(bars: int = 8) -> list[list[tuple[float, float, int]]]:
    return [_run(bars, 72), _run(bars, 48, step=1 / 4, per_bar=4, span=4)]


K846 = nc.MovementKey("BWV", "846", 1)


# ---- keys and populations -------------------------------------------------------------------------------

def check_movement_key_refuses_a_malformed_address() -> None:
    for bad in (("", "846", 1), ("BWV", "", 1), ("BWV", "846", 0), ("BWV", "846", True), ("BWV", 846, 1)):
        with pytest.raises(AssertionError):
            nc.MovementKey(*bad)
    assert nc.MovementKey("BWV", "846a", 1).label == "BWV 846a.1"


def check_key_from_triple_reads_a_triple_and_refuses_anything_else() -> None:
    assert nc.key_from_triple(["BWV", "846", 1], source="t") == K846
    for bad in (["BWV", "846"], ["BWV", 846, 1], ["BWV", "846", "1"], ["BWV", "846", False], {"catalog": "BWV"}):
        with pytest.raises(AssertionError):
            nc.key_from_triple(bad, source="fixture")


def check_bwv_keys_refuses_tokens_without_an_ordinal_and_duplicates() -> None:
    assert nc.bwv_keys("846.1 988.31")[1] == nc.MovementKey("BWV", "988", 31)
    for bad in ("846", "846.x", ".1", "846.1 846.1", "   ", "846.1.2"):
        with pytest.raises(AssertionError):
            nc.bwv_keys(bad)


def _fixture_population(**over: object) -> nc.Population:
    """A one-member Population for a reader fixture. Its recipe is inert: nothing here re-derives."""
    fields = dict(name="x", voice_counts=(2,), family=nc.FAMILY_STREAMS, selection="r1_figural", members=(K846,),
                  design_bars=None, bar_measure=nc.BAR_MEASURE_MOVEMENT, cite="fixture", gate_overrides={},
                  also_report_under="", also_report_reading="",
                  derive=nc.Recipe(base="preludes", parent="", union=(), plus="", candidates="",
                                   keep="r1_figural", numbers_in="", numbers_not_in="", without=""))
    return nc.Population(**{**fields, **over})


def check_the_pinned_populations_are_the_design_lists() -> None:
    """The lists sec 3 measured, read back out of `data/selection/populations.yaml` through its loader."""
    fig3, fig13 = nc.population("fig3"), nc.population("fig13")
    own_846 = nc.POPULATION_DATA.movement_sets["own_texture_846"].members
    assert len(fig3.members) == 14 and own_846[0] in fig3.members
    assert set(fig13.members) == set(fig3.members) - set(own_846) and len(fig13.members) == 13
    exclusions_0405 = nc.POPULATION_DATA.movement_sets["catalogue_key_wrong_0405"].members
    assert set(exclusions_0405) <= set(fig13.members) and len(nc.population("fig13_no_0405").members) == 11
    assert len(nc.population("prel2fig").members) == 15
    assert set(nc.population("motion2").members) <= set(nc.population("prel2fig").members)
    assert len(nc.population("inv2fig").members) == 13 and len(nc.population("lute").members) == 3
    trusted4, solo = nc.population("trusted4"), nc.population("fig4_solo")
    assert len(trusted4.members) == 93 and set(solo.members) <= set(trusted4.members)
    contaminated = nc.POPULATION_DATA.movement_sets["contaminated_4v"].members
    assert set(nc.population("fig4_solo_clean").members) == set(solo.members) - set(contaminated)
    assert len(nc.population("fig4_solo_clean").members) == 6
    assert len({p.name for p in nc.POPULATIONS}) == len(nc.POPULATIONS)
    assert [p.name for p in nc.POPULATIONS if nc.overlap_max_of(p) != nc.STREAM_OVERLAP_MAX] == ["plus850"]
    assert fig3.selection == "rev2_figural" and nc.population("prel2fig").selection == "r1_figural"
    assert {n for p in nc.POPULATIONS for n in p.voice_counts} == {2, 3, 4}, "the file carries every N the design measured"


def check_a_population_refuses_a_bad_descriptor() -> None:
    _fixture_population()
    for override in ({"voice_counts": (1,)}, {"voice_counts": ()}, {"voice_counts": (3, 2)}, {"voice_counts": (2, 2)},
                     {"voice_counts": (True, 2)}, {"voice_counts": [2]}, {"members": ()}, {"members": (K846, K846)},
                     {"bar_measure": "bars"}, {"also_report_under": "r1_figural"}):
        with pytest.raises(AssertionError):
            _fixture_population(**override)
    with pytest.raises(AssertionError, match="voice_counts"):
        _ = _fixture_population(voice_counts=(2, 3)).voices    # a single-count reader never takes one of several


def check_without_refuses_to_drop_a_non_member() -> None:
    with pytest.raises(AssertionError):
        nc.without(nc.population("fig3"), nc.bwv_keys("847.1"), name="x", design_bars=None, cite="fixture")


# ---- the one geometry -----------------------------------------------------------------------------------

def check_r1_runner_needs_half_the_bar_covered_by_sixteenth_iois() -> None:
    assert nc.runner_r1([i / 16 for i in range(16)], 0.0, 1.0)
    assert nc.runner_r1([i / 16 for i in range(8)] + [0.5], 0.0, 1.0)        # exactly half
    assert not nc.runner_r1([i / 16 for i in range(7)] + [0.5], 0.0, 1.0)    # 6 sixteenths + an eighth
    assert not nc.runner_r1([i / 8 for i in range(8)], 0.0, 1.0)             # eighths never run
    assert not nc.runner_r1([], 0.0, 1.0)


def check_onset_role_separates_held_tacet_runner_and_companion() -> None:
    assert nc.onset_role(0, 0.6, 0.0, 16) == nc.ROLE_HELD
    assert nc.onset_role(0, 0.4, 0.0, 16) == nc.ROLE_TACET
    assert nc.onset_role(16, 1.0, 1.0, 16) == nc.ROLE_RUNNER
    assert nc.onset_role(16, 1.0, 0.4, 16) == nc.ROLE_COMPANION                # dense but off the currency
    assert nc.onset_role(2, 1.0, 0.0, 16) == nc.ROLE_HELD
    assert nc.onset_role(6, 1.0, 0.0, 16) == nc.ROLE_COMPANION


def check_an_onset_runner_that_is_not_an_r1_runner_is_r_prime_never_r() -> None:
    assert nc.bar_role(nc.ROLE_RUNNER, False) == nc.ROLE_ONSET_RUNNER
    assert nc.bar_role(nc.ROLE_COMPANION, True) == nc.ROLE_RUNNER
    assert nc.bar_role(nc.ROLE_HELD, False) == nc.ROLE_HELD


def check_the_revision2_onset16_runner_refuses_eighths_and_sparse_bars() -> None:
    assert nc.onset16_runner([i / 16 for i in range(8)], 0.5)
    assert not nc.onset16_runner([i / 8 for i in range(4)], 0.5)
    assert not nc.onset16_runner([0.0, 1 / 16, 2 / 16], 0.5)                 # 3 of 8 slots
    assert not nc.onset16_runner([0.0], 0.5)


def check_voice_bars_carry_a_tie_across_the_barline_without_an_onset() -> None:
    stream = nc.stream_of(1, [nc.TickNote(0.5, _WHOLE // 2, _WHOLE // 2 + _WHOLE, 60, 1),
                              nc.TickNote(1.5, _WHOLE * 3 // 2, _WHOLE * 2, 67, 2)], _PPQ)
    first, second = nc.voice_bars(stream, 1.0, 2, 0.25)
    assert first.onsets == (0.5,) and first.coverage == pytest.approx(0.5) and first.lo == first.hi == 60
    assert second.onsets == (1.5,) and second.coverage == pytest.approx(1.0) and (second.lo, second.hi) == (60, 67)
    assert second.median == 60                                              # the tie weighs a half, the new note a half


def check_currency_unit_refuses_a_texture_with_nothing_quarter_or_faster() -> None:
    slow = nc.Stream(1, (nc.Note(0.0, 0.5, 60), nc.Note(0.5, 1.0, 62)), (0.0, 0.5), 0.0, 0.0)
    with pytest.raises(AssertionError):
        nc.currency_unit([slow])


def check_sounding_reads_the_latest_onset_only_while_it_sounds() -> None:
    stream = nc.stream_of(1, [nc.TickNote(0.0, 0, _WHOLE // 8, 60, 1), nc.TickNote(0.0, 0, _WHOLE // 8, 64, 1),
                              nc.TickNote(0.5, _WHOLE // 2, _WHOLE // 2 + _WHOLE // 4, 62, 1)], _PPQ)
    assert nc.sounding(stream, 0.0).pitch == 64 and nc.sounding(stream, 0.0625).pitch == 64
    assert nc.sounding(stream, 0.25) is None and nc.sounding(stream, -0.1) is None
    assert nc.sounding(stream, 0.6).pitch == 62


# ---- identity -----------------------------------------------------------------------------------------------

def check_resolve_names_a_triple_that_no_longer_resolves_or_resolves_twice() -> None:
    conn = _db()
    conn.executemany("INSERT INTO vMovement (ID, catalog, catalog_number, ordinal) VALUES (?, ?, ?, ?)",
                     [(1, "BWV", "846", 1), (2, "BWV", "847", 1), (3, "BWV", "847", 1)])
    assert nc.resolve(conn, [K846]) == {K846: 1}
    with pytest.raises(AssertionError, match="BWV 848.1"):
        nc.resolve(conn, [nc.MovementKey("BWV", "848", 1)])
    with pytest.raises(AssertionError, match="more than one"):
        nc.resolve(conn, [nc.MovementKey("BWV", "847", 1)])
    with pytest.raises(AssertionError, match="duplicate"):
        nc.resolve(conn, [K846, K846])


# ---- STREAMS selection ------------------------------------------------------------------------------------------

def check_a_clean_runner_over_companion_pair_is_accepted_in_rank_order() -> None:
    conn = _db()
    _add(conn, 1, K846, list(reversed(_clean_pair())))
    verdict, piece = nc.select_streams(conn, K846, 2)
    assert verdict.accepted and nc.passes(verdict, "r1_figural") and nc.passes(verdict, "rev2_figural"), verdict.reasons
    assert piece is not None and piece.n_bars == 8 and piece.unit == pytest.approx(1 / 16)
    assert [s.source for s in piece.voices] == [2, 1]                     # rank order, not actuator order
    assert piece.bars[0][0].role == nc.ROLE_RUNNER and piece.bars[0][1].role == nc.ROLE_COMPANION
    assert piece.runners(3) == (0,) and piece.lone_runner(3) == 0
    assert piece.attack_at(1, 0.25) and not piece.attack_at(1, 0.3) and piece.attack_at(1, 0.24, late_tolerance=0.01)


def _rejected(voices: list[list[tuple[float, float, int]]], key: nc.MovementKey = K846, n: int = 2) -> nc.Verdict:
    conn = _db()
    _add(conn, 1, key, voices)
    verdict, piece = nc.select_streams(conn, key, n)
    assert not verdict.accepted and piece is None
    return verdict


def check_streams_refuse_a_chordal_stream() -> None:
    upper, lower = _clean_pair()
    lower = lower + [(off, gate, pitch - 12) for off, gate, pitch in lower[:8]]
    assert any("chordal" in r for r in _rejected([upper, lower]).reasons)


def check_streams_refuse_gates_that_overlap_the_next_onset() -> None:
    upper, lower = _clean_pair()
    assert any("overlapping" in r for r in _rejected([upper, [(o, 0.5, p) for o, _, p in lower]]).reasons)


def check_streams_refuse_crossing_voices() -> None:
    upper, lower = _clean_pair()
    lower = [(o, g, 90 if o < 1 else p) for o, g, p in lower]
    assert any("crossing" in r for r in _rejected([upper, lower]).reasons)


def check_streams_refuse_a_stray_actuator_share() -> None:
    upper, lower = _clean_pair()
    stray = [(float(b), 0.25, 60) for b in range(6)]
    verdict = _rejected([upper, lower, stray])
    assert verdict.live_voices == 2 and any("stray" in r for r in verdict.reasons)


def check_streams_refuse_solo_string_and_duplicate_sources() -> None:
    assert "solo string source" in _rejected(_clean_pair(), nc.MovementKey("BWV", "1009", 1)).reasons
    assert any("duplicate" in r for r in _rejected(_clean_pair(), nc.MovementKey("BWV", "846a", 1)).reasons)


def check_streams_refuse_the_wrong_live_stream_count() -> None:
    upper, lower = _clean_pair()
    verdict = _rejected([upper, lower, _run(8, 60, step=1 / 8, per_bar=8, span=4)])
    assert verdict.live_voices == 3 and verdict.reasons == ("3 live streams",)


def check_streams_refuse_a_metre_change_and_a_movement_the_corpus_could_not_bar() -> None:
    conn = _db()
    _add(conn, 1, K846, _clean_pair())
    conn.execute("INSERT INTO tMovementMetre VALUES (1, 960, 3, 4)")
    verdict, piece = nc.select_streams(conn, K846, 2)
    assert piece is None and verdict.reasons == ("metre changes (1)",) and verdict.live_voices == 2
    unbarred = _db()
    _add(unbarred, 1, K846, _clean_pair())
    unbarred.execute("UPDATE tNote SET bar = NULL WHERE Offset > 3")
    verdict, piece = nc.select_streams(unbarred, K846, 2)
    assert piece is None and verdict.reasons == (nc.REASON_UNBARRED,)


# ---- the two bar clocks ---------------------------------------------------------------------------------------

def check_bar_clock_faults_name_the_notes_stored_in_another_bar() -> None:
    rows = [nc.TickNote(0.0, 0, _WHOLE, 60, 1), nc.TickNote(1.0, _WHOLE, 2 * _WHOLE, 62, 2),
            nc.TickNote(2.0, 2 * _WHOLE, 3 * _WHOLE, 64, 4)]
    assert [r.pitch for r in nc.bar_clock_faults(rows, 1.0)] == [64]
    assert nc.bar_clock_faults(rows[:2], 1.0) == []
    assert nc.bar_clock_faults([nc.TickNote(0.0, 0, _WHOLE, 60, None)], 1.0) == []   # nothing stored to compare
    for bad in (0.0, -1.0):
        with pytest.raises(AssertionError):
            nc.bar_clock_faults(rows, bad)


def check_assert_bar_clock_rejects_a_rotated_bar_column_and_a_missing_one() -> None:
    rows = [nc.TickNote(0.0, 0, _WHOLE, 60, 1), nc.TickNote(1.0, _WHOLE, 2 * _WHOLE, 62, 2)]
    nc.assert_bar_clock(K846, rows, 1.0)
    rotated = [nc.TickNote(r.offset, r.onset_tick, r.release_tick, r.pitch, r.bar + 1) for r in rows]
    with pytest.raises(AssertionError, match="rotated"):
        nc.assert_bar_clock(K846, rotated, 1.0)
    with pytest.raises(AssertionError, match="no bar number"):
        nc.assert_bar_clock(K846, rows + [nc.TickNote(2.0, 2 * _WHOLE, 3 * _WHOLE, 64, None)], 1.0)
    with pytest.raises(AssertionError, match="no bar number"):
        nc.assert_bar_clock(K846, [], 1.0)


def check_selection_stops_on_a_movement_whose_stored_bars_are_rotated() -> None:
    """An anacrusis the load consumed differently would show up exactly here, in both families."""
    streams = _db()
    _add(streams, 1, K846, _clean_pair(), bar_shift=1)
    with pytest.raises(AssertionError, match="rotated"):
        nc.select_streams(streams, K846, 2)
    lines = _db()
    _add(lines, 1, K846, _four(), bar_shift=-1)
    with pytest.raises(AssertionError, match="rotated"):
        nc.select_lines(lines, K846, 4)


def check_bar_clock_reads_an_upbeat_as_bar_1_of_both_clocks() -> None:
    conn = _db()
    upper, lower = _clean_pair()
    _add(conn, 1, K846, [[(o + 0.25, g, p) for o, g, p in upper], [(o + 0.25, g, p) for o, g, p in lower]])
    clock = nc.bar_clock(conn, K846)
    assert clock.metre == "4/4" and clock.anacrusis == pytest.approx(0.25) and clock.disagreeing == 0
    assert clock.notes == sum(len(v) for v in _clean_pair())
    report = nc.bar_clock_report(conn, [_fixture_population()])
    assert report["movements"] == 1 and report["disagreeing_notes"] == 0
    assert report["members_with_an_anacrusis"] == [
        {"movement": ["BWV", "846", 1], "metre": "4/4", "anacrusis_whole_notes": 0.25}]


def check_bar_clock_refuses_a_movement_the_corpus_gave_no_metre() -> None:
    conn = _db()
    _add(conn, 1, K846, _clean_pair())
    conn.execute("UPDATE tMovement SET time_num = NULL, time_den = NULL WHERE ID = 1")
    with pytest.raises(AssertionError, match="no metre"):
        nc.bar_clock(conn, K846)


def check_metre_change_census_counts_a_change_the_bar_clock_cannot_see() -> None:
    """Why the refusal reads tMovementMetre and not the bar clock: a movement can change metre and keep a bar
    clock that agrees note for note, so a clock check alone would pass it."""
    conn = _db()
    k861 = nc.MovementKey("BWV", "861", 1)
    _add(conn, 1, K846, _clean_pair())
    _add(conn, 2, k861, _clean_pair())
    conn.execute("INSERT INTO tMovementMetre VALUES (2, 0, 4, 4)")   # a change that keeps the head bar length
    pop = _fixture_population(members=(K846, k861))
    census = nc.metre_change_census(conn, [pop])
    assert census["metred_preferred_movements"] == 2 and census["with_a_tMovementMetre_row"] == 1
    assert census["naming_a_metre_tMovement_does_not"] == 0
    assert census["bar_clocks_disagree"] == 0 and census["bar_clocks_disagree_and_metre_changes"] == 0
    assert census["change_metre_yet_bar_clocks_agree"] == 1, "a clock check alone would have called this clean"
    assert census["pinned_members_that_change_metre"] == {"x": ["BWV 861.1"]}


def check_the_corpus_bar_clock_pass_ignores_a_junk_note_as_the_geometry_does() -> None:
    """The whole-corpus disagreement pass reads the same NOTES as `bar_clock_faults`, which reads
    `read_actuators` and so leaves out tNoteJunk. The input that tells the two readings apart is a junk note
    stored in the wrong bar: counted, it makes a clean movement disagree. Both readings must see it while it
    is a real note, and neither once it is junk."""
    conn = _db()
    _add(conn, 1, K846, _clean_pair())
    pop = _fixture_population()
    conn.execute("INSERT INTO tNote (actuator, midiNote, onset_tick, release_tick, Offset, bar) "
                 "VALUES (101, 60, 0, 240, 0.0, 9)")
    assert nc.metre_change_census(conn, [pop])["bar_clocks_disagree"] == 1, "the fixture must rotate one note"
    assert nc.bar_clock(conn, K846).disagreeing == 1
    conn.execute("INSERT INTO tNoteJunk SELECT ID FROM tNote WHERE bar = 9")
    assert nc.metre_change_census(conn, [pop])["bar_clocks_disagree"] == 0, "junk is not a bar-clock fault"
    assert nc.bar_clock(conn, K846).disagreeing == 0


def check_the_census_names_the_populations_it_covers() -> None:
    """The reading claimed every pinned population while the caller passed eleven of the twelve: the twelfth,
    mine_b3_change_beat's accepted_2v_preludes, is defined there and stages this same test over its members."""
    conn = _db()
    _add(conn, 1, K846, _clean_pair())
    pop = _fixture_population()
    census = nc.metre_change_census(conn, [pop])
    assert census["populations_censused_here"] == ["x"]
    assert set(census["pinned_members_that_change_metre"]) == {"x"}  # type: ignore[arg-type]
    assert nc.members_that_change_metre(conn, [pop]) == {"x": []}
    with pytest.raises(AssertionError, match="at least one population"):
        nc.members_that_change_metre(conn, [])


def check_metre_change_census_sees_the_rotation_a_metre_change_does_cause() -> None:
    conn = _db()
    _add(conn, 1, K846, _clean_pair(), bar_shift=1)
    conn.execute("INSERT INTO tMovementMetre VALUES (1, 960, 3, 4)")
    pop = _fixture_population()
    census = nc.metre_change_census(conn, [pop])
    assert census["bar_clocks_disagree"] == 1 and census["bar_clocks_disagree_and_metre_changes"] == 1
    assert census["change_metre_yet_bar_clocks_agree"] == 0
    assert census["naming_a_metre_tMovement_does_not"] == 1


# ---- LINES4 selection -------------------------------------------------------------------------------------------

def _four(bars: int = 10) -> list[list[tuple[float, float, int]]]:
    bass = _run(bars, 36, step=1 / 4, per_bar=4, span=4)
    # the tenor cycles 3 pitches against the alto's 4, so the two are NOT one line at an octave registration
    return [_run(bars, 84), _run(bars, 67, step=1 / 8, per_bar=8, span=4),
            _run(bars, 55, step=1 / 8, per_bar=8, span=3), bass, [(o, g, p + 12) for o, g, p in bass]]


def check_lines_merges_an_octave_registration_and_trusts_four_clean_lines() -> None:
    conn = _db()
    _add(conn, 1, K846, _four())
    verdict, piece = nc.select_lines(conn, K846, 4)
    assert verdict.accepted and nc.passes(verdict, "fig_solo"), verdict.reasons
    assert verdict.live_voices == 4 and verdict.census_full_bars == 10 and verdict.one_runner_share == 1.0
    assert piece is not None and piece.voices[3].copies == 2 and piece.bars[0][0].role == nc.ROLE_RUNNER


def check_doubling_merge_refuses_a_line_a_fifth_away_or_on_other_onsets() -> None:
    line = [nc.TickNote(i / 4, i * _PPQ, (i + 1) * _PPQ, 48 + i % 4, 1) for i in range(40)]
    fifth = [nc.TickNote(n.offset, n.onset_tick, n.release_tick, n.pitch + 7, n.bar) for n in line]
    octave = [nc.TickNote(n.offset, n.onset_tick, n.release_tick, n.pitch - 12, n.bar) for n in line]
    shifted = [nc.TickNote(n.offset, n.onset_tick + 1, n.release_tick, n.pitch + 12, n.bar) for n in line]
    groups = nc.doubling_groups({1: line, 2: fifth, 3: octave, 4: shifted})
    assert sorted(sorted(g) for g in groups) == [[1, 3], [2], [4]]


def _lines4_rejected(voices: list[list[tuple[float, float, int]]], metre_change: bool = False) -> nc.Verdict:
    conn = _db()
    _add(conn, 1, K846, voices)
    if metre_change:
        conn.execute("INSERT INTO tMovementMetre VALUES (1, 0, 3, 4)")
    verdict, piece = nc.select_lines(conn, K846, 4)
    assert not verdict.accepted and piece is None
    return verdict


def check_lines_refuses_a_polyphonic_line_a_metre_change_and_too_few_full_bars() -> None:
    voices = _four()
    voices[1] = voices[1] + [(o, g, p - 3) for o, g, p in voices[1] if o < 3]
    assert "polyphonic" in _lines4_rejected(voices).reasons[0]
    assert _lines4_rejected(_four(), metre_change=True).reasons == ("metre changes (1)",)
    assert _lines4_rejected(_four(bars=6)).reasons == ("6 full bars",)


def check_lines_refuses_crossing_inner_lines() -> None:
    voices = _four()
    alto, tenor = voices[1], voices[2]
    voices[1] = [(o, g, p - 12 if o < 3 else p) for o, g, p in alto]
    voices[2] = [(o, g, p + 12 if o < 3 else p) for o, g, p in tenor]
    reasons = _lines4_rejected(voices).reasons
    assert any("rank-unstable" in r for r in reasons) and any("slice crossing" in r for r in reasons)


def check_line_monophony_leaves_out_the_last_two_bars() -> None:
    rows = [nc.TickNote(float(b), b * _WHOLE, (b + 1) * _WHOLE, 60, b + 1) for b in range(10)]
    tail = [nc.TickNote(9.0, 9 * _WHOLE, 10 * _WHOLE, 64, 10), nc.TickNote(8.0, 8 * _WHOLE, 9 * _WHOLE, 64, 9)]
    assert nc.line_monophony(rows + tail, _PPQ, 10) == (0.0, 0.0)
    body = [nc.TickNote(1.0, _WHOLE, 2 * _WHOLE, 64, 2)]
    chord, _ = nc.line_monophony(rows + body, _PPQ, 10)
    assert chord == pytest.approx(2 / 9)


def check_lines_base_keeps_keyboard_scope_with_four_sounding_actuators_only() -> None:
    conn = _db()
    _add(conn, 1, K846, _four())
    _add(conn, 2, nc.MovementKey("BWV", "1050", 1), _four(), section="orchestral", genre="concerto")
    conn.execute("UPDATE tWork SET scoring = 'Orchestra' WHERE ID = 2")
    three = _four()[:3]
    _add(conn, 3, nc.MovementKey("BWV", "900", 1), three + [[(0.0, 0.25, 40)]])
    conn.execute("INSERT INTO tNoteJunk SELECT ID FROM tNote WHERE actuator = 304")
    assert nc.lines_base(conn, nc.POPULATION_DATA.bases["keyboard_lines"]) == (K846,)


# ---- staging, labels, harmony ---------------------------------------------------------------------------------

def check_staged_dir_refuses_a_path_instead_of_a_topic() -> None:
    assert nc.staged_dir("populations").parts[-3:] == ("mined", "nvoice", "populations")
    for bad in ("a/b", "a\\b", ".", "..", "", "../populations"):
        with pytest.raises(AssertionError):
            nc.staged_dir(bad)


def check_write_provenance_records_stamp_triples_and_live_ids(tmp_path: Path) -> None:
    conn = _db()
    conn.execute("INSERT INTO vMovement (ID, catalog, catalog_number, ordinal) VALUES (7, 'BWV', '846', 1)")
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) VALUES ('load', '2.0.0', '2026-09-17T15:23:02')")
    path = nc.write_provenance(tmp_path / "t", conn=conn, db_path="x/canonical.db", tool="fixture",
                               populations={"p": (K846,)}, extra={"note": 1})
    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["corpus"] == {"schema": "canonical", "db_label": "canonical.db",
                                "derivations": ["load@2.0.0@2026-09-17T15:23:02"]}
    assert record["populations"] == {"p": [["BWV", "846", 1]]} and record["movements"] == [7]
    assert record["caveats"] == [nc.CAVEAT_0471] and record["note"] == 1
    with pytest.raises(AssertionError, match="overwrite"):
        nc.write_provenance(tmp_path, conn=conn, db_path="canonical.db", tool="f", populations={"p": (K846,)},
                            extra={"corpus": "forged"})
    with pytest.raises(AssertionError, match="848"):
        nc.write_provenance(tmp_path, conn=conn, db_path="canonical.db", tool="f",
                            populations={"p": nc.bwv_keys("848.1")})


def _staged() -> tuple[dict, dict, dict]:
    stamp = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@1@x"]}
    args = {"feats": [{"n": 95, "cat": "BWV", "num": "846", "ord": 1}]}
    detected = {"corpus": stamp, "pieces": [{"piece_id": 95, "devices": [
        {"name": "D.close", "bars": "3-4"}, {"name": "D.trade", "bars": "1-4"}]}]}
    return args, detected, {"corpus": stamp, "movements": [95]}


def check_device_labels_read_the_staged_run_through_its_own_catalogue_identity() -> None:
    args, detected, provenance = _staged()
    labels = nc.device_labels_from(args, detected, provenance, source="fixture")
    assert labels == {K846: {0: "D.trade", 1: "D.trade", 2: "D.close", 3: "D.close"}}


def check_a_run_movement_no_feat_identifies_is_recorded_never_resolved() -> None:
    """The staged preludes run: 96 movements, 96 detected pieces, 92 feats (#0484's pre-rebuild ids)."""
    args, detected, provenance = _staged()
    provenance["movements"] = [95, 1627]
    detected["pieces"].append({"piece_id": 1627, "devices": [{"name": "D.solo", "bars": "1-2"}]})
    staged = nc.staged_labels(args, detected, provenance, source="fixture", slice_name="preludes", required=[K846])
    assert list(staged.labels) == [K846] and staged.unidentified == (1627,)
    assert staged.record() == {"slice": "preludes", "corpus": provenance["corpus"],
                               nc.UNIDENTIFIED_FIELD: [1627]}
    with pytest.raises(AssertionError, match="carry no device labels"):
        nc.staged_labels(args, detected, provenance, source="fixture", slice_name="preludes",
                         required=[nc.MovementKey("BWV", "847", 1)])


def check_device_labels_refuse_a_mixed_run_an_unknown_piece_device_or_range() -> None:
    faults = [
        lambda a, d, p: p.update(corpus={"schema": "canonical", "db_label": "canonical.db", "derivations": []}),
        lambda a, d, p: d["pieces"][0].update(piece_id=96),
        lambda a, d, p: d["pieces"][0]["devices"].append({"name": "D.fugue", "bars": "1"}),
        lambda a, d, p: d["pieces"][0]["devices"][0].update(bars="3-x"),
        lambda a, d, p: a["feats"].append({"n": 96, "cat": "BWV", "num": "847", "ord": 1}),
        lambda a, d, p: p.update(movements=[]),
    ]
    for fault in faults:
        args, detected, provenance = _staged()
        fault(args, detected, provenance)
        with pytest.raises(AssertionError):
            nc.device_labels_from(args, detected, provenance, source="fixture")


def check_chord_windows_spell_members_and_refuse_unknown_labels() -> None:
    window = nc.chord_window(1.0, 0.5, 7, "dom7")
    assert window.members == frozenset({7, 11, 2, 5}) and window.triad == frozenset({7, 11, 2})
    windows = (nc.chord_window(0.0, 0.5, 0, "major"), window)
    assert nc.chord_at(windows, 0.25).root_pc == 0 and nc.chord_at(windows, 0.75) is None
    assert nc.chord_at(windows, 1.2) is window and nc.chord_at(windows, 1.5) is None
    for bad in ((0.0, 0.5, 0, "quartal"), (0.0, 0.0, 0, "major"), (0.0, 0.5, 12, "major")):
        with pytest.raises(AssertionError):
            nc.chord_window(*bad)
