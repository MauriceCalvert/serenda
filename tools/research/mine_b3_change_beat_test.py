"""tools/research/mine_b3_change_beat: the owed B3 change-beat measurement.

Falsifiers first (E007): the break-grammar contract reader refuses a malformed file and a movement it does not
name, and each pre-stated measure is pinned on a hand-built two-voice bar whose answer is known. No corpus.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_b3_change_beat as b3  # noqa: E402
import nvoice_corpus as nc  # noqa: E402
from texture_grammar_test import _piece, _runner, _stream  # noqa: E402


def check_the_contract_reader_refuses_a_malformed_break_grammar(tmp_path: Path) -> None:
    good = tmp_path / "good.yaml"
    good.write_text("preludes:\n  BWV 860: {movement: 1, contract: swap_dialogue}\n", encoding="utf-8")
    table = b3.contracts(good)
    assert b3.contract_of(nc.MovementKey("BWV", "860", 1), table) == "swap_dialogue"
    for name, text in (("empty.yaml", "preludes: {}\n"), ("no_contract.yaml", "preludes:\n  BWV 860: {movement: 1}\n"),
                       ("not_mapping.yaml", "- a\n")):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        with pytest.raises(AssertionError):
            b3.contracts(path)
    for key in (nc.MovementKey("BWV", "860", 2), nc.MovementKey("BWV", "861", 1)):
        with pytest.raises(AssertionError):
            b3.contract_of(key, table)


def check_size_bins_and_restatement_verdicts() -> None:
    assert [b3.size_bin(x) for x in (0, -2, 3, 5, 6, -7, 9, 11, 12, 14)] == [
        "repeat", "step", "third", "fourth", "tritone", "fifth", "sixth", "seventh", "octave", "beyond_octave"]
    first = [(0.0, 60), (0.25, 64)]
    assert b3.restatement(first, [(0.0, 60), (0.25, 64)]) == "exact"
    assert b3.restatement(first, [(0.0, 62), (0.25, 66)]) == "transposed"
    assert b3.restatement(first, [(0.0, 62), (0.25, 65)]) == "same_contour"
    assert b3.restatement(first, [(0.0, 62), (0.25, 60)]) == "same_rhythm_only"
    assert b3.restatement(first, [(0.0, 62)]) == "different_rhythm"
    assert b3.restatement([], []) == "different_rhythm"


def check_timing_names_a_held_an_attacked_a_later_and_an_absent_member() -> None:
    notes = [nc.Note(0.25, 0.625, 60), nc.Note(0.625, 0.75, 64)]
    assert b3.timing(notes, 0, 0.5) == "held_over_half"
    assert b3.timing([nc.Note(0.5, 0.75, 67)], 7, 0.5) == "attacked_at_half"
    assert b3.timing(notes, 4, 0.5) == "later_in_beat"
    assert b3.timing(notes, 7, 0.5) == "absent"


def check_the_bar_reading_finds_a_change_exactly_at_the_half() -> None:
    assert b3.bar_kind([(0, "major")] * 4, 4) == "one"
    assert b3.bar_kind([(0, "major"), (0, "major"), (7, "major"), (7, "major")], 4) == "two"
    assert b3.bar_kind([(0, "major"), (7, "major"), (7, "major"), (7, "major")], 4) == "other"
    assert b3.bar_kind([(0, "major"), (7, "major"), (0, "major"), (0, "major")], 4) == "one"   # a flicker collapses
    assert b3.bar_kind(None, 4) is None


def check_a_bass_attacking_the_new_root_at_the_half_is_measured_as_such() -> None:
    top = _stream(1, _runner(2, 72))
    bass = _stream(2, [(0.0, 0.5, 48), (0.5, 0.5, 43), (1.0, 1.0, 48)])
    windows = (nc.chord_window(0.0, 0.5, 0, "major"), nc.chord_window(0.5, 0.5, 7, "major"),
               nc.chord_window(1.0, 1.0, 0, "major"))
    tally, counts = b3.measure([b3.Loaded(_piece([top, bass]), windows, ("t",))])
    assert counts["t|simple_duple"] == {"two": 1}
    key = ("t|simple_duple", "any_runner_context")
    assert tally.shares[(*key, "root_lower_voice_in_change_beat")] == [1, 1]
    assert tally.dists[(*key, "root_change_beat_by_companion")] == {"attacked_at_half": 1}
    peer = (*key, "peer")
    assert tally.shares[(*peer, "lower_attacks_the_half")] == [1, 1]
    assert tally.dists[(*peer, "lower_move_into_the_half")] == {"fourth": 1}
    assert tally.shares[(*peer, "lower_sounds_next_root_at_downbeat")] == [1, 1]
    assert tally.dists[(*peer, "lower_last_pitch_minus_next_root_pc")] == {"7": 1}


def check_the_copied_bar_reading_still_answers_exactly_as_mine_half_bar_clock_does() -> None:
    """The PIN on the copy (mine_b3_change_beat module docstring). This tool owns a copy of that tool's four
    reading steps rather than calling its privates, so the copy is compared with the original here -- the one
    place reaching into `mine_half_bar_clock._*` is legitimate, because detecting a fork IS the purpose. If
    either side is changed alone, this fails instead of the two readings drifting apart in silence."""
    import mine_half_bar_clock as hb  # noqa: PLC0415  -- imported here: the pin is this test, not the tool
    for value in (0.25, 1 / 3, 0.3333333, 2.0, 0.0625):
        assert b3.quantise(value) == hb._q(value)
    for roots in ([0, 7, 0, 0], [0, 0, 7, 7], [0, 7, 7, 0], [5, 5, 5, 5], [0, 7, 2, 9]):
        assert b3.collapse(roots) == hb._collapse(roots)
        assert b3.changes(b3.collapse(roots)) == hb._changes(hb._collapse(roots))
    windows = (nc.chord_window(0.0, 0.5, 0, "major"), nc.chord_window(0.5, 0.5, 7, "major"),
               nc.chord_window(1.0, 0.25, 0, "major"), nc.chord_window(1.5, 0.5, 5, "major"))
    piece = _piece([_stream(1, _runner(2, 72)), _stream(2, [(0.0, 1.0, 48), (1.0, 1.0, 43)])])
    reader = b3.bar_roots(windows, piece)
    rows = [(w.onset, w.end - w.onset, w.root_pc, w.quality) for w in windows]
    onsets = [hb._q(r[0]) for r in rows]
    for bar in range(piece.n_bars):
        expect = hb._bar_roots(rows, onsets, Fraction(piece.time_num, piece.time_den) * bar, piece.time_num,
                               Fraction(1, piece.time_den))
        assert reader.bar(bar) == expect, f"bar {bar + 1}: the copy and the original disagree"
    assert reader.bar(0) == [(0, "major"), (0, "major"), (7, "major"), (7, "major")]
    assert reader.bar(1) is None, "bar 2's third beat is covered by no window, so the bar is unnamed"


def check_the_bar_reader_refuses_a_ragged_grid_and_a_negative_bar() -> None:
    good = {"starts": (Fraction(0), Fraction(1)), "ends": (Fraction(1), Fraction(2)),
            "labels": ((0, "major"), (7, "major")), "bar_len": Fraction(1), "beat": Fraction(1, 4), "beats": 4}
    assert b3.BarRoots(**good).bar(0) == [(0, "major")] * 4
    for bad in ({"labels": ((0, "major"),)},                                   # one label short
                {"starts": (Fraction(1), Fraction(0))},                        # windows out of order
                {"beats": 0},                                                  # no beats in a bar
                {"beats": 3},                                                  # three quarters is not this bar
                {"beat": Fraction(0)}):                                        # a beat of no length
        with pytest.raises(AssertionError):
            b3.BarRoots(**{**good, **bad})
    with pytest.raises(AssertionError):
        b3.BarRoots(**good).bar(-1)


def check_every_population_key_carries_a_stated_status() -> None:
    """The design population and the post-hoc widening are staged apart, and a population with no stated
    status throws rather than being staged as if it were the measurement."""
    assert b3.status_of("prel2fig|simple_duple") == b3.PRIMARY
    assert b3.status_of("prel2fig_swap_dialogue|compound_duple") == b3.PRIMARY
    assert b3.status_of("motion2|simple_duple") == b3.PRIMARY
    assert b3.status_of("accepted_2v_preludes|simple_duple") == b3.WIDENING
    assert b3.status_of("inv2fig_comparison|simple_duple") == b3.COMPARISON
    with pytest.raises(AssertionError):
        b3.status_of("lute|simple_duple")


def check_the_report_shelves_the_design_population_apart_from_the_widening() -> None:
    top = _stream(1, _runner(2, 72))
    bass = _stream(2, [(0.0, 0.5, 48), (0.5, 0.5, 43), (1.0, 1.0, 48)])
    windows = (nc.chord_window(0.0, 0.5, 0, "major"), nc.chord_window(0.5, 0.5, 7, "major"),
               nc.chord_window(1.0, 1.0, 0, "major"))
    piece = _piece([top, bass])
    tally, counts = b3.measure([b3.Loaded(piece, windows, ("prel2fig", "accepted_2v_preludes"))])
    report = b3.record(tally, counts)
    assert sorted(report) == sorted(["population_status", b3.PRIMARY, b3.WIDENING, b3.COMPARISON])
    assert report[b3.PRIMARY]["bar_kinds"] == {"prel2fig|simple_duple": {"two": 1}}
    assert report[b3.WIDENING]["bar_kinds"] == {"accepted_2v_preludes|simple_duple": {"two": 1}}
    assert report[b3.COMPARISON] == {"bar_kinds": {}, "tables": {}}
    primary = report[b3.PRIMARY]["tables"]["prel2fig|simple_duple|any_runner_context"]
    assert primary["root_lower_voice_in_change_beat"] == {"hits": 1, "n": 1, "share": 1.0}
    assert primary["root_change_beat_by_companion"] == {"n": 1, "shares": {"attacked_at_half": 1.0}}
    widened = report[b3.WIDENING]["tables"]["accepted_2v_preludes|simple_duple|any_runner_context"]
    assert widened["root_lower_voice_in_change_beat"] == primary["root_lower_voice_in_change_beat"]
