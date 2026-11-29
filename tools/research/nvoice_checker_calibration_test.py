"""tools/research/nvoice_checker_calibration: the production checker over Bach at 2, 3 and 4 voices.

Falsifiers first (E007): every reader and rule here is shown REJECTING what it must refuse -- a gate before its
onset, a note with no gate row, an unknown fault kind, a fault wider than the texture, an empty or bar-less rate --
and the listing rule is shown leaving out what it must not list. No corpus: the checker is the real one, fed
hand-built notes whose faults are known.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_checker_calibration as cal  # noqa: E402
import nvoice_corpus as nc  # noqa: E402
from checker.piece_checker_faults import PieceFault  # noqa: E402
from common.domain import Note  # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
_KEY = nc.MovementKey("BWV", "846", 1)
_QUARTER = Fraction(1, 4)


def _note(pitch: int, onset: Fraction, duration: Fraction, voice: int, ornament: str | None = None) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, ornament=ornament)


def _fault(kind: str, onset: Fraction, voices: tuple[int, ...], severity: str = "warning") -> PieceFault:
    return PieceFault(kind=kind, onset=onset, voices=voices, detail="fixture", severity=severity)


def _movement(faults: dict[str, tuple[PieceFault, ...]], *, voices: int = 3, bars: int = 10,
              key: nc.MovementKey = _KEY) -> cal.CheckedMovement:
    return cal.CheckedMovement(key=key, movement_id=1, voices=voices, metre=(4, 4), bars=bars, notes=1,
                               dropped_notes=0, chord_groups=0, collapse_refusals=0, faults=faults)


def _row(kind: str, count: int, rate: float, tier: str) -> dict[str, object]:
    return {"tier": tier, "arity": [1], "count": count, "by_severity": {}, "rate_per_100_bars": rate,
            "rate_per_100_bars_per_unit": rate, "movements_firing": 1, "corpus_check_retiers_to_warning": False}


# ---- metre and gates ------------------------------------------------------------------------------------------

def check_a_thirty_second_denominator_is_refused_and_a_sixteenth_is_not() -> None:
    assert "12/32" in cal.metre_refusal((12, 32))
    assert cal.metre_refusal((4, 4)) == "" and cal.metre_refusal((12, 8)) == "" and cal.metre_refusal((12, 16)) == ""


def check_onset_gates_refuse_a_release_before_its_onset() -> None:
    with pytest.raises(AssertionError):
        cal.onset_gates([(960, 900)], lambda tick: Fraction(tick, _WHOLE), _PPQ)


def check_onset_gates_keep_the_longest_gate_of_a_chord() -> None:
    gates = cal.onset_gates([(0, 240), (0, 480), (480, 960)], lambda tick: Fraction(tick, _WHOLE), _PPQ)
    assert gates == {Fraction(0): Fraction(1, 4), Fraction(1, 4): Fraction(1, 4)}   # 480 of 1920 ticks beats 240


def check_gate_reading_refuses_a_note_without_a_gate() -> None:
    with pytest.raises(AssertionError):
        cal.gate_reading([_note(60, Fraction(0), _QUARTER, 0)], {0: {}})
    with pytest.raises(AssertionError):
        cal.gate_reading([_note(60, Fraction(0), _QUARTER, 1)], {0: {Fraction(0): _QUARTER}})


def check_gate_reading_clips_floors_and_leaves_ornaments_whole() -> None:
    notes = [_note(60, Fraction(0), _QUARTER, 0), _note(62, _QUARTER, _QUARTER, 0),
             _note(64, Fraction(1, 2), _QUARTER, 0), _note(65, Fraction(3, 4), _QUARTER, 0, ornament="trill")]
    gates = {0: {Fraction(0): Fraction(1, 8), _QUARTER: Fraction(1, 2), Fraction(1, 2): Fraction(0)}}
    read = cal.gate_reading(notes, gates)
    assert [n.duration for n in read] == [Fraction(1, 8), _QUARTER, cal.MIN_GATE, _QUARTER]
    assert read[3] is notes[3]


def check_chord_groups_count_co_onsets_inside_one_voice_only() -> None:
    notes = [_note(60, Fraction(0), _QUARTER, 0), _note(64, Fraction(0), _QUARTER, 0),
             _note(48, Fraction(0), _QUARTER, 1), _note(62, _QUARTER, _QUARTER, 0)]
    assert cal.chord_groups(notes) == 1


def check_bars_of_refuses_no_notes_and_counts_the_last_onsets_bar() -> None:
    with pytest.raises(AssertionError):
        cal.bars_of([], (4, 4))
    assert cal.bars_of([_note(60, Fraction(9, 4), _QUARTER, 0)], (3, 4)) == 4


# ---- tiers, units, rates ------------------------------------------------------------------------------------

def check_tier_of_refuses_an_unknown_kind() -> None:
    with pytest.raises(AssertionError):
        cal.tier_of("physical_leap")
    assert cal.tier_of("range") == cal.TIER_ERROR
    assert cal.tier_of("unprepared_dissonance") == cal.TIER_CADENCE
    assert cal.tier_of("parallel_perfect") == cal.TIER_WARNING


def check_units_refuse_a_fault_wider_than_the_texture() -> None:
    with pytest.raises(AssertionError):
        cal.units(2, 3)
    assert (cal.units(3, 2), cal.units(4, 2), cal.units(4, 1), cal.units(3, 0)) == (3, 6, 4, 1)


def check_rate_refuses_zero_bars_or_units() -> None:
    with pytest.raises(AssertionError):
        cal.rate(1, 0)
    with pytest.raises(AssertionError):
        cal.rate(1, 10, 0)
    assert cal.rate(3, 200) == 1.5 and cal.rate(3, 100, 3) == 1.0


# ---- the production checker is what runs ----------------------------------------------------------------------

def check_the_production_checker_reports_parallel_fifths_and_an_out_of_range_note() -> None:
    fifths = [_note(72, Fraction(0), _QUARTER, 0), _note(74, _QUARTER, _QUARTER, 0),
              _note(65, Fraction(0), _QUARTER, 1), _note(67, _QUARTER, _QUARTER, 1)]
    kinds = {(f.kind, f.severity) for f in cal.run_checker(fifths, (4, 4))}
    assert ("parallel_perfect", "warning") in kinds
    high = fifths + [_note(100, Fraction(1, 2), _QUARTER, 0)]
    assert ("range", "error") in {(f.kind, f.severity) for f in cal.run_checker(high, (4, 4))}


# ---- tables, deltas, listing ----------------------------------------------------------------------------------

def check_kind_table_withholds_a_per_unit_rate_for_mixed_arity() -> None:
    faults = (_fault("masked_resolution", Fraction(0), (0, 1)), _fault("masked_resolution", Fraction(1), (0, 1, 2)),
              _fault("range", Fraction(2), (1,), severity="error"))
    table = cal.kind_table([_movement({cal.READING_IOI: faults})], 3, cal.READING_IOI)
    assert table["masked_resolution"]["rate_per_100_bars_per_unit"] is None
    assert table["masked_resolution"]["rate_per_100_bars"] == 20.0
    assert table["range"]["rate_per_100_bars_per_unit"] == 3.333   # one voice fault over 10 bars x 3 voices
    assert table["range"]["by_severity"] == {"error": 1} and table["range"]["tier"] == cal.TIER_ERROR


def check_reading_delta_names_faults_found_in_one_reading_only() -> None:
    shared = _fault("unprepared_dissonance", Fraction(0), (0, 1))
    faults = {cal.READING_IOI: (shared, _fault("unprepared_dissonance", Fraction(1), (0, 1))),
              cal.READING_GATE: (shared, _fault("unprepared_dissonance", Fraction(2), (1, 2)),
                                 _fault("unprepared_dissonance", Fraction(3), (0, 2)))}
    assert cal.reading_delta([_movement(faults)], "unprepared_dissonance") == {"ioi_only": 1, "gate_only": 2}


def check_beyond_needs_a_firing_target_above_the_reference() -> None:
    assert not cal.beyond(None, None)
    assert not cal.beyond(_row("range", 0, 0.0, cal.TIER_ERROR), None)
    assert cal.beyond(_row("range", 1, 0.5, cal.TIER_ERROR), None)
    assert not cal.beyond(_row("range", 2, 1.0, cal.TIER_ERROR), _row("range", 3, 1.0, cal.TIER_ERROR))
    assert cal.beyond(_row("range", 2, 1.1, cal.TIER_ERROR), _row("range", 3, 1.0, cal.TIER_ERROR))


def check_operator_list_leaves_out_warnings_and_kinds_within_every_reference() -> None:
    refs = (nc.population("prel2fig").name, cal.CALIBRATION)
    tables = {
        nc.population("fig13").name: {"parallel_perfect": _row("parallel_perfect", 9, 9.0, cal.TIER_WARNING),
                        "literal_repeat": _row("literal_repeat", 1, 0.5, cal.TIER_ERROR),
                        "unprepared_dissonance": _row("unprepared_dissonance", 5, 4.0, cal.TIER_CADENCE)},
        nc.population("fig4_solo_clean").name: {"range": _row("range", 1, 0.3, cal.TIER_ERROR)},
        nc.population("prel2fig").name: {"literal_repeat": _row("literal_repeat", 4, 2.0, cal.TIER_ERROR),
                           "unprepared_dissonance": _row("unprepared_dissonance", 2, 3.0, cal.TIER_CADENCE)},
        cal.CALIBRATION: {"literal_repeat": _row("literal_repeat", 3, 1.0, cal.TIER_ERROR),
                          "unprepared_dissonance": _row("unprepared_dissonance", 9, 5.0, cal.TIER_CADENCE)}}
    listed = {(row["population"], row["kind"]): row for row in cal.operator_list(tables, refs)}
    assert set(listed) == {(nc.population("fig13").name, "unprepared_dissonance"), (nc.population("fig4_solo_clean").name, "range")}
    assert listed[(nc.population("fig13").name, "unprepared_dissonance")]["beyond"] == [nc.population("prel2fig").name]
    assert listed[(nc.population("fig4_solo_clean").name, "range")]["references"] == {nc.population("prel2fig").name: 0.0, cal.CALIBRATION: 0.0}


def check_both_readings_keeps_only_faults_the_gate_reading_also_finds() -> None:
    kept = _fault("masked_resolution", Fraction(1), (0, 1))
    ioi = (kept, _fault("masked_resolution", Fraction(2), (0, 1)), _fault("voice_unison", Fraction(1), (0, 1)))
    gate = (_fault("masked_resolution", Fraction(1), (0, 1)), _fault("masked_resolution", Fraction(2), (1, 2)))
    assert cal.both_readings(ioi, gate) == (kept,)


def check_gate_ioi_median_refuses_unpaired_or_ornament_only_readings() -> None:
    plain = [_note(60, Fraction(0), _QUARTER, 0), _note(62, _QUARTER, _QUARTER, 0), _note(64, Fraction(1, 2), _QUARTER, 0)]
    gated = cal.gate_reading(plain, {0: {Fraction(0): Fraction(1, 8), _QUARTER: _QUARTER, Fraction(1, 2): _QUARTER}})
    assert cal.gate_ioi_median(plain, gated) == 1.0
    with pytest.raises(AssertionError):
        cal.gate_ioi_median(plain, gated[:2])
    trill = [_note(60, Fraction(0), _QUARTER, 0, ornament="trill")]
    with pytest.raises(AssertionError):
        cal.gate_ioi_median(trill, trill)


# ---- the corpus-shape guards refuse ---------------------------------------------------------------------------

def check_the_corpus_shape_guards_refuse_every_disagreement() -> None:
    cal.require_single_metre(1, _KEY)
    with pytest.raises(AssertionError):
        cal.require_single_metre(2, _KEY)
    with pytest.raises(AssertionError):
        cal.require_single_metre(0, _KEY)
    cal.require_grid_metre((4, 4), (4, 4), _KEY)
    with pytest.raises(AssertionError):
        cal.require_grid_metre((4, 4), (2, 2), _KEY)
    cal.require_bar_agreement(17, 17, _KEY)
    with pytest.raises(AssertionError):
        cal.require_bar_agreement(17, 18, _KEY)
    cal.require_calibration_voices(cal.CALIBRATION_VOICES, 1)
    with pytest.raises(AssertionError):
        cal.require_calibration_voices(3, 1)


def check_single_metre_refuses_a_grid_with_two_segments() -> None:
    class _Segment:
        def __init__(self, num: int, den: int) -> None:
            self.num, self.den = num, den

    class _Metre:
        def __init__(self, segments: list[_Segment]) -> None:
            self.segments = segments

    class _Grid:
        def __init__(self, segments: list[_Segment]) -> None:
            self.metre = _Metre(segments)

    assert cal.single_metre(_Grid([_Segment(3, 4)]), _KEY) == (3, 4)
    with pytest.raises(AssertionError):
        cal.single_metre(_Grid([_Segment(4, 4), _Segment(3, 4)]), _KEY)


# ---- fault lines are 1-based, with the in-bar offset ----------------------------------------------------------

def check_fault_line_numbers_bars_from_one_and_keeps_the_in_bar_offset() -> None:
    first = cal.fault_line(_fault("range", Fraction(0), (0,), severity="error"), cal.READING_IOI, (4, 4))
    assert first.startswith("ioi bar 1+0 voices [0] range [error]:")
    late = cal.fault_line(_fault("voice_unison", Fraction(29) + Fraction(1, 16), (0, 1)), cal.READING_GATE, (4, 4))
    assert late.startswith("gate bar 30+1/16 voices [0, 1] voice_unison [warning]:")
    triple = cal.fault_line(_fault("range", Fraction(9, 4), (2,), severity="error"), cal.READING_IOI, (3, 4))
    assert triple.startswith("ioi bar 4+0 voices [2] range [error]:")     # 3/4: bar 4 starts at 9/4
    compound = cal.fault_line(_fault("range", Fraction(13, 8), (1,), severity="error"), cal.READING_IOI, (6, 8))
    assert compound.startswith("ioi bar 3+1/8 voices [1] range [error]:")  # 6/8 bars are 3/4 long


def check_fault_lines_keep_only_the_named_tiers_and_the_two_readings() -> None:
    faults = {cal.READING_IOI: (_fault("range", Fraction(0), (0,), severity="error"),
                                _fault("parallel_perfect", Fraction(1), (0, 1))),
              cal.READING_BOTH: (_fault("range", Fraction(0), (0,), severity="error"),)}
    lines = cal.fault_lines([_movement(faults)], (cal.TIER_ERROR,))
    assert lines == {_KEY.label: ["ioi bar 1+0 voices [0] range [error]: fixture"]}


# ---- what the artefact must say -------------------------------------------------------------------------------

def check_the_unmeasurable_kinds_are_named_and_a_firing_stops_the_run() -> None:
    record = cal.cannot_run_record({nc.population("fig13").name: {"literal_repeat": _row("literal_repeat", 1, 0.5, cal.TIER_ERROR)}})
    assert set(record["kinds"]) == {"span_boundary", "unwarranted_chromatic", "cross_relation", "chord_not_stated",
                                    "unrooted_arrival"} and record["fired_in_this_run"] == []
    assert record["kinds"]["span_boundary"]["production_tier"] == cal.TIER_ERROR
    assert record["kinds"]["cross_relation"]["production_tier"] == cal.TIER_WARNING
    with pytest.raises(AssertionError):
        cal.cannot_run_record({nc.population("fig13").name: {"cross_relation": _row("cross_relation", 1, 0.5, cal.TIER_ERROR)}})


def check_the_range_expectation_is_stated_and_read_from_the_faults() -> None:
    clean = cal.PopulationRun(name=nc.population("fig13").name, voices=3, cite="fixture",
                              movements=(_movement({cal.READING_IOI: ()}),), refusals=(), readings=(cal.READING_IOI,))
    held = cal.range_record([clean])
    assert held["held"] is True and held["per_population"][nc.population("fig13").name]["count_ioi"] == 0
    fires = cal.PopulationRun(name=nc.population("prel2fig").name, voices=2, cite="fixture", movements=(
        _movement({cal.READING_IOI: (_fault("range", Fraction(29), (0,), severity="error"),)}, voices=2),),
        refusals=(), readings=(cal.READING_IOI,))
    breached = cal.range_record([clean, fires])
    assert breached["held"] is False
    row = breached["per_population"][nc.population("prel2fig").name]
    assert row["count_ioi"] == 1 and row["movements"] == [_KEY.label]
    assert row["lines"] == ["ioi bar 30+0 voices [0] range [error]: fixture"]
    assert "BREACHED" in breached["expectation"]
    assert "OCTAVE DISPLACEMENT" in breached["triage"] and "BWV 847.1 bar 30" in breached["triage"]


def check_the_census_bar_unit_is_cited_only_where_the_census_measured_it() -> None:
    assert cal.CENSUS_FULL_BARS[nc.population("fig4_solo_clean").name] == 158
    assert nc.population("fig13").name not in cal.CENSUS_FULL_BARS
    run = cal.PopulationRun(name=nc.population("fig4_solo_clean").name, voices=4, cite="fixture",
                            movements=(_movement({cal.READING_IOI: ()}, voices=4, bars=308),), refusals=(),
                            readings=(cal.READING_IOI,))
    record = cal.population_record(run)
    assert (record["checked_bars"], record["census_full_bars"]) == (308, 158)
    other = cal.population_record(cal.PopulationRun(name=nc.population("fig13").name, voices=3, cite="fixture",
                                                    movements=(_movement({cal.READING_IOI: ()}),), refusals=(),
                                                    readings=(cal.READING_IOI,)))
    assert other["census_full_bars"] is None and "movement bars" in str(other["bar_unit"])
