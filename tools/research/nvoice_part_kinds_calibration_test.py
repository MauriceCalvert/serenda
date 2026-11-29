"""tools/research/nvoice_part_kinds_calibration: the part kinds' Bach calibration, its OWN logic on synthetic parts.

No corpus is read. Each movement is built through the census's own `build_piece` from tick rows, the way the census
test builds them, and each case is one the hand-built texture makes obvious: two trebles in lockstep thirds (a
sustained fusion, agreeing bar for bar with the census's classification), a unison run onto a 5 -> 1 bar line (rule 2's
listing with the bass's two pitches), a held unison that a 6/4 bar judges differently under the two beats (the both-
beats record), the per-composer report with its pooled row only beside two composers, and the hard check refusing a
collision inside its window.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_part_kinds_calibration as cal  # noqa: E402
from checker.part_collision_ruler import collision_report  # noqa: E402
from checker.part_slices import slice_table  # noqa: E402
from common.pair_relations_load import load_pair_relations  # noqa: E402
from nvoice_formation_load import load_formations  # noqa: E402
from nvoice_movement_key import MovementKey  # noqa: E402
from nvoice_part_map import REVIEW_AUTO, MappedPart, PartMapEntry  # noqa: E402
from nvoice_parts_address import CANONICAL_DB, PartsAddress  # noqa: E402
from nvoice_parts_piece import PartsPiece, build_piece  # noqa: E402
from nvoice_stream_read import TickNote  # noqa: E402

PPQ = 480
WHOLE = 4 * PPQ
Q = 0.25
PARAMS = load_formations().params
RELATIONS = load_pair_relations()
BOUNDS = cal.bounds_from("trio_3", RELATIONS)


def _rows(notes: list[tuple[float, float, int]]) -> tuple[TickNote, ...]:
    return tuple(TickNote(o, round(o * WHOLE), round((o + d) * WHOLE), p, None) for o, d, p in notes)


def _quarters(pitches: list[int], start: float = 0.0) -> list[tuple[float, float, int]]:
    return [(start + i * Q, Q, p) for i, p in enumerate(pitches)]


def _trio(notes: dict[int, list[tuple[float, float, int]]], *, metre: tuple[int, int] = (3, 4),
          composer: str = "J. S. Bach", number: str = "9999") -> PartsPiece:
    parts = tuple(MappedPart(name, actuator, name, "", "", False)
                  for name, actuator in (("treble_1", 1), ("treble_2", 2), ("bass", 3)))
    address = PartsAddress(CANONICAL_DB, MovementKey("BWV", number, 1), "")
    entry = PartMapEntry(address, "trio_sonata", REVIEW_AUTO, parts, (), "", (), "")
    return build_piece(entry, {o: _rows(n) for o, n in notes.items()}, PPQ, metre, (), composer, "bodies")


def _thirds(composer: str = "J. S. Bach", number: str = "9999") -> PartsPiece:
    line = [72, 74, 76, 77, 76, 74, 72, 71, 72]
    return _trio({1: _quarters(line), 2: _quarters([p - 4 for p in line]),
                  3: [(0.0, 0.75, 48), (0.75, 0.75, 43), (1.5, 0.75, 48)]}, composer=composer, number=number)


def _arrival() -> PartsPiece:
    """The trebles on D5 on bar 1's last beat and bar 2's downbeat, the bass G2 -> C3 into the bar line."""
    return _trio({1: [(0.0, 0.5, 79), (0.5, Q, 74), (0.75, Q, 74), (1.0, 0.5, 76)],
                  2: [(0.0, 0.5, 67), (0.5, Q, 74), (0.75, Q, 74), (1.0, 0.5, 71)],
                  3: [(0.0, 0.5, 36), (0.5, Q, 43), (0.75, 0.75, 48)]})


def check_the_ruler_sees_the_census_notes_as_exact_images() -> None:
    piece = _arrival()
    notes = cal.src_notes(piece)
    census = [n for stream in piece.streams for n in stream.notes]
    assert len(notes) == len(census)
    assert all(ours.onset == Fraction(n.off) and ours.onset + ours.duration == Fraction(n.end)
               for ours, n in zip(notes, census))
    assert {n.voice for n in notes} == {0, 1, 2}


def check_a_census_time_is_recovered_on_the_tick_grid_not_as_its_binary_image() -> None:
    # BWV 129/5's onset tick 9868 at ppq 120: a float whose binary image the tick grid refuses
    assert cal.on_tick_grid(9868 / 480) == Fraction(9868, 480) and not cal.off_tick_grid(9868 / 480)
    assert cal.on_tick_grid(round(1 / 3, 6)) == Fraction(1, 3) and not cal.off_tick_grid(round(1 / 3, 6))


def check_a_census_time_off_the_tick_grid_is_read_at_its_nearest_tick_and_counted() -> None:
    # tick 1 of a ppq-1024 file (4096 per whole): 0.9375 grid ticks, read at the nearest and counted
    assert cal.off_tick_grid(1 / 4096)
    assert cal.on_tick_grid(1 / 4096) == Fraction(1, 3840)


def check_lockstep_thirds_are_one_fusion_hit_agreeing_with_the_census_bar_for_bar() -> None:
    record = cal.measure(_thirds(), "trio_sonata", PARAMS, RELATIONS, BOUNDS)
    assert record["part_fusion"] == [{"pair": "treble_1~treble_2", "bars": [1, 3]}]
    assert record["part_collision"] == [] and "both_beats" not in record
    assert record["same_language"] == {"pairs": 3, "agreeing": 3, "disagreements": []}


def check_rule_2_lists_the_arrival_with_the_bass_pitches_and_passes_the_run() -> None:
    record = cal.measure(_arrival(), "trio_sonata", PARAMS, RELATIONS, BOUNDS)
    assert record["rule2_exempted"] == [{"pair": "treble_1~treble_2", "bar": 2, "time": 0.75, "bass": "bass",
                                         "pitches": [43, 48]}]
    assert record["part_collision"] == []


def check_a_six_four_bar_is_recorded_under_both_beats() -> None:
    """A unison held half a whole note: two beats of 6/4 by `beat_length` (a collision), two thirds of one by the
    census's `beat_of` (none)."""
    piece = _trio({1: [(0.0, Q, 72), (Q, 0.5, 74), (0.75, Q, 76), (1.0, Q, 77), (1.25, Q, 79)],
                   2: [(0.0, Q, 69), (Q, 0.5, 74), (0.75, Q, 71), (1.0, Q, 72), (1.25, Q, 74)],
                   3: [(0.0, 1.5, 36)]}, metre=(6, 4))
    record = cal.measure(piece, "obbligato", PARAMS, RELATIONS, BOUNDS)
    assert record["both_beats"] == {"metres": ["6/4"], "part_collision_beat_length": 1,
                                    "part_collision_census_beat_of": 0}
    assert [h["conditions"] for h in record["part_collision"]] == [["held_unison"]]


def check_the_report_is_per_composer_with_a_pooled_row_only_beside_two() -> None:
    records = [cal.measure(_thirds(), "trio_sonata", PARAMS, RELATIONS, BOUNDS),
               cal.measure(_thirds(composer="corelli", number="9998"), "trio_sonata", PARAMS, RELATIONS, BOUNDS),
               cal.measure(_arrival(), "obbligato", PARAMS, RELATIONS, BOUNDS)]
    report = cal.class_report(records, frozenset({"trio_sonata"}))
    assert list(report["trio_sonata"]) == ["J. S. Bach", "corelli", cal.POOLED]
    assert "hits" in report["trio_sonata"]["J. S. Bach"]["part_fusion"]
    assert "hits" not in report["obbligato"]["J. S. Bach"]["part_fusion"]
    assert "attacks" not in report["obbligato"]["J. S. Bach"]["rule2_exempted"]
    assert list(report["obbligato"]) == ["J. S. Bach"]
    bach = report["trio_sonata"]["J. S. Bach"]
    assert (bach["movements"], bach["bars"], bach["part_fusion"]["count"]) == (1, 3, 1)
    assert bach["part_fusion"]["per_100_bars"] == round(100 / 3, 3)
    assert report["trio_sonata"][cal.POOLED]["part_fusion"]["count"] == 2
    assert report["obbligato"]["J. S. Bach"]["rule2_exempted"]["count"] == 1
    assert cal.same_language_report(records)["corelli"] == {"pairs": 3, "agreeing": 3, "disagreements": []}


def _hard_piece(collide: bool) -> PartsPiece:
    """Sixteen bars of 3/4 (whole notes 0-12); the trebles either park on D5 through bar 9 or keep a third apart."""
    line = [72, 74, 76] * 16
    t2 = [p - 4 for p in line]
    if collide:
        t2[24:27] = line[24:27] = [74, 74, 74]
    return _trio({1: _quarters(line), 2: _quarters(t2), 3: [(i * 0.75, 0.75, 48) for i in range(16)]})


def check_the_hard_check_refuses_a_collision_in_its_window_and_dumps_the_notes() -> None:
    piece = _hard_piece(collide=True)
    table = slice_table(notes=cal.src_notes(piece), bar_lines=tuple(Fraction(x) for x in piece.bar_lines))
    beats = tuple(Fraction(b) for b in piece.bar_beats)
    report = collision_report(table, cal.distinct_pairs(piece), RELATIONS, beats, BOUNDS.collision_max_beats)
    assert report.hits and cal.HARD_WINDOW[0] <= report.hits[0].start < cal.HARD_WINDOW[1]
    with pytest.raises(AssertionError, match="HARD CHECK FAILED.*treble_1: .*@10.25"):
        cal.hard_check(piece, table, report, {"part_fusion": [], "rule2_exempted": []}, RELATIONS)


def check_the_hard_check_passes_a_clean_window() -> None:
    piece = _hard_piece(collide=False)
    table = slice_table(notes=cal.src_notes(piece), bar_lines=tuple(Fraction(x) for x in piece.bar_lines))
    beats = tuple(Fraction(b) for b in piece.bar_beats)
    report = collision_report(table, cal.distinct_pairs(piece), RELATIONS, beats, BOUNDS.collision_max_beats)
    out = cal.hard_check(piece, table, report, {"part_fusion": [], "rule2_exempted": []}, RELATIONS)
    assert (out["part_fusion"], out["part_collision"], out["unison_joint_attacks"]) == (0, 0, {})


def check_the_bounds_come_from_the_named_formation_file() -> None:
    assert (BOUNDS.formation, BOUNDS.source) == ("trio_3", "data/formations/trio_3.yaml")
    assert (BOUNDS.fusion_max_bars, BOUNDS.collision_max_beats) == (1, 1)
    with pytest.raises(AssertionError):
        cal.bounds_from("no_such_formation", RELATIONS)
