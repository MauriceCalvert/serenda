"""The suite splitter (#0461): what a cut keeps, what it restates, and every input it refuses.

The fixtures build tiny type-1 MIDI files in memory (a meta track and one note track, ppq 96, so
a 4/4 bar is 384 ticks) and cut them the way `split_suite_sources_cli.py` cuts a whole suite.
Each refusal ships with the input it must reject (E008).
"""
from __future__ import annotations

import os

import mido
import pytest
import yaml

from corpus.tools.canonical.source_names import parse_source_name
from corpus.tools.canonical.source_rules_load import load_movement_rules
from corpus.tools.suite_split import absolute, note_spans, split_movement
from corpus.tools.suite_split_table import (SplitMovement, load_split_table, output_name)

_PPQ = 96
_BAR = 384
_TOOLS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       "..", "..", "src", "corpus", "tools"))
_TABLE = os.path.join(_TOOLS, "cello_suite_split.yaml")


def _source(notes: list[tuple[int, int, int]], *, sigs: tuple[tuple[int, int, int], ...] = ((0, 4, 4),),
            program_at: int = 0) -> mido.MidiFile:
    """notes are (onset, release, pitch); sigs are (tick, numerator, denominator)."""
    meta = sorted([(t, mido.MetaMessage("time_signature", numerator=n, denominator=d))
                   for t, n, d in sigs], key=lambda e: e[0])
    body = [(program_at, mido.Message("program_change", channel=0, program=42))]
    for on, off, pitch in notes:
        body += [(on, mido.Message("note_on", channel=0, note=pitch, velocity=80)),
                 (off, mido.Message("note_off", channel=0, note=pitch, velocity=0))]
    midi = mido.MidiFile(type=1, ticks_per_beat=_PPQ)
    for timed in (meta, sorted(body, key=lambda e: (e[0], e[1].type != "note_off"))):
        track, now = mido.MidiTrack(), 0
        for tick, msg in timed:
            track.append(msg.copy(time=tick - now))
            now = tick
        midi.tracks.append(track)
    return midi


def _movement(segments, *, pickup: int = 0, repair: str = "", seams=(), dropped=()) -> SplitMovement:
    return SplitMovement(1, "Allemande", pickup, tuple(tuple(s) for s in segments), repair,
                         tuple(seams), tuple(dropped))


def _onsets(midi: mido.MidiFile) -> list[tuple[int, int]]:
    for timed in map(absolute, midi.tracks):
        note_spans(timed)                          # every output track still pairs cleanly
    return sorted((tick, msg.note) for timed in map(absolute, midi.tracks)
                  for tick, msg in timed if msg.type == "note_on" and msg.velocity > 0)


def check_a_pickup_opens_bar_one_with_the_rest_before_it() -> None:
    source = _source([(100, 196, 60), (384, 480, 62), (480, 576, 64)])
    cut = split_movement(source, _movement([[384, 768]], pickup=96), "p")
    assert _onsets(cut) == [(_BAR - 96, 62), (_BAR, 64)]


def check_a_removed_range_closes_up_behind_the_movement() -> None:
    source = _source([(0, 96, 60), (384, 480, 61), (768, 864, 62)])
    cut = split_movement(source, _movement([[0, 384], [768, 1152]], repair="r"), "p")
    assert _onsets(cut) == [(0, 60), (_BAR, 62)]


def check_what_is_in_force_at_the_start_is_restated_at_tick_zero() -> None:
    source = _source([(0, 96, 60), (384, 480, 62)], sigs=((0, 4, 4), (384, 3, 4)))
    cut = split_movement(source, _movement([[384, 768]]), "provenance")
    meta, body = (absolute(t) for t in cut.tracks)
    sigs = [(t, m.numerator) for t, m in meta if m.type == "time_signature"]
    assert sigs == [(0, 3)]
    assert (0, "provenance") in [(t, m.text) for t, m in meta if m.type == "text"]
    assert [(t, m.program) for t, m in body if m.type == "program_change"] == [(0, 42)]


def check_a_note_sounding_across_a_cut_refuses() -> None:
    source = _source([(0, 96, 60), (300, 500, 62), (500, 596, 64)])
    with pytest.raises(AssertionError, match="across a cut"):
        split_movement(source, _movement([[0, 384]]), "p")


def check_a_release_landing_exactly_on_a_cut_refuses() -> None:
    source = _source([(0, 384, 60), (384, 480, 62)])
    with pytest.raises(AssertionError, match="across a cut"):
        split_movement(source, _movement([[0, 384]]), "p")


def check_a_start_that_is_not_the_movements_first_note_refuses() -> None:
    source = _source([(0, 96, 60), (400, 496, 62)])
    with pytest.raises(AssertionError, match="first note"):
        split_movement(source, _movement([[384, 768]]), "p")


def check_a_pickup_of_a_whole_bar_refuses() -> None:
    source = _source([(0, 96, 60), (384, 480, 62)])
    with pytest.raises(AssertionError, match="a bar or more"):
        split_movement(source, _movement([[384, 768]], pickup=_BAR), "p")


def check_an_anacrusis_marker_in_force_refuses() -> None:
    source = _source([(0, 96, 60), (384, 480, 62)], sigs=((0, 4, 4), (300, 1, 8)))
    with pytest.raises(AssertionError, match="anacrusis marker"):
        split_movement(source, _movement([[384, 768]]), "p")


# --- the repairs a movement carries (#0474) ------------------------------------------------

def check_a_seam_pulls_the_following_section_onto_the_bar_grid() -> None:
    source = _source([(0, 96, 60), (288, 400, 61), (408, 504, 62)])
    cut = split_movement(source, _movement([[0, 600]], seams=[(408, -24)], repair="r"), "p")
    assert _onsets(cut) == [(0, 60), (288, 61), (_BAR, 62)]


def check_a_pulled_seam_truncates_the_note_still_sounding_to_it() -> None:
    source = _source([(0, 96, 60), (288, 400, 61), (408, 504, 62)])
    cut = split_movement(source, _movement([[0, 600]], seams=[(408, -24)], repair="r"), "p")
    spans = [span for timed in map(absolute, cut.tracks) for span in note_spans(timed)]
    assert (288, _BAR) in spans                          # gate 112 cut to 96, not 112


def check_a_pushed_seam_leaves_the_sounding_note_alone() -> None:
    source = _source([(0, 96, 60), (288, 360, 61), (372, 468, 62)])
    cut = split_movement(source, _movement([[0, 600]], seams=[(372, 12)], repair="r"), "p")
    spans = [span for timed in map(absolute, cut.tracks) for span in note_spans(timed)]
    assert _onsets(cut) == [(0, 60), (288, 61), (_BAR, 62)] and (288, 360) in spans


def check_a_seam_on_a_segment_boundary_still_opens_its_gap() -> None:
    source = _source([(0, 96, 60), (600, 696, 61)])
    movement = _movement([[0, 384], [600, 984]], seams=[(600, 24)], repair="r")
    assert _onsets(split_movement(source, movement, "p")) == [(0, 60), (_BAR + 24, 61)]


def check_a_dropped_metre_leaves_only_what_is_in_force_at_the_start() -> None:
    source = _source([(0, 96, 60), (384, 480, 61)], sigs=((0, 4, 4), (384, 3, 4)))
    cut = split_movement(source, _movement([[0, 768]], dropped=[384], repair="r"), "p")
    meta = absolute(cut.tracks[0])
    assert [(t, m.numerator) for t, m in meta if m.type == "time_signature"] == [(0, 4)]


def check_a_seam_that_is_not_a_note_onset_refuses() -> None:
    source = _source([(0, 96, 60), (408, 504, 61)])
    with pytest.raises(AssertionError, match="no note's onset"):
        split_movement(source, _movement([[0, 600]], seams=[(400, -16)], repair="r"), "p")


def check_a_seam_that_would_silence_a_sounding_note_refuses() -> None:
    source = _source([(0, 300, 60), (300, 396, 61)])
    with pytest.raises(AssertionError, match="silences"):
        split_movement(source, _movement([[0, 600]], seams=[(300, -300)], repair="r"), "p")


# --- the table -------------------------------------------------------------------------------

_SUITE = {"source": "bwv1007.mid", "work": "Cello Suite", "bwv": 1007, "number": 1,
          "key_token": "G", "removed": [],
          "movements": [{"ordinal": 1, "title": "Prelude", "pickup": 0, "segments": [[0, 100]]},
                        {"ordinal": 2, "title": "Allemande", "pickup": 0, "segments": [[100, 200]]}]}


def _load(tmp_path, suite: dict):
    path = tmp_path / "table.yaml"
    path.write_text(yaml.safe_dump({"suites": [suite]}), encoding="utf-8")
    return load_split_table(str(path))


def _edited(**movement_two) -> dict:
    movements = [_SUITE["movements"][0], {**_SUITE["movements"][1], **movement_two}]
    return {**_SUITE, "movements": movements}


def check_a_well_formed_table_loads(tmp_path) -> None:
    (suite,) = _load(tmp_path, _SUITE)
    assert [m.title for m in suite.movements] == ["Prelude", "Allemande"]


def check_a_gap_in_the_coverage_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="missing"):
        _load(tmp_path, _edited(segments=[[110, 200]]))


def check_an_overlap_in_the_coverage_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="claimed twice"):
        _load(tmp_path, _edited(segments=[[90, 200]]))


@pytest.mark.parametrize("title", ["../Gigue", "Gig/ue", "Gig\\ue", "..", "."])
def check_a_title_that_is_a_path_refuses(tmp_path, title: str) -> None:
    with pytest.raises(AssertionError):
        _load(tmp_path, _edited(title=title))


def check_a_movement_of_several_ranges_without_a_repair_refuses(tmp_path) -> None:
    suite = {**_edited(segments=[[100, 150], [160, 200]]), "removed": [[150, 160]]}
    with pytest.raises(AssertionError, match="repair"):
        _load(tmp_path, suite)


def check_a_seam_outside_the_movements_segments_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="not inside any segment"):
        _load(tmp_path, _edited(seams=[[50, -8]], repair="r"))


def check_a_seam_of_zero_ticks_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="non-zero shift"):
        _load(tmp_path, _edited(seams=[[150, 0]], repair="r"))


def check_seam_ticks_out_of_order_refuse(tmp_path) -> None:
    with pytest.raises(AssertionError, match="increasing and distinct"):
        _load(tmp_path, _edited(seams=[[160, -8], [150, -8]], repair="r"))


def check_a_seam_that_is_not_a_pair_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match=r"\[tick, shift\] pair"):
        _load(tmp_path, _edited(seams=[[150]], repair="r"))


def check_a_dropped_metre_outside_the_movements_segments_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="not inside any segment"):
        _load(tmp_path, _edited(dropped_metres=[50], repair="r"))


def check_a_repair_without_a_seam_or_a_second_range_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="repair"):
        _load(tmp_path, _edited(repair="r"))


def check_a_seam_without_a_repair_text_refuses(tmp_path) -> None:
    with pytest.raises(AssertionError, match="repair"):
        _load(tmp_path, _edited(seams=[[150, -8]]))


def check_ordinals_out_of_order_refuse(tmp_path) -> None:
    with pytest.raises(AssertionError, match="ordinals"):
        _load(tmp_path, _edited(ordinal=3))


def check_the_committed_table_names_parse_to_their_own_work_and_ordinal() -> None:
    rules = load_movement_rules(os.path.join(_TOOLS, "canonical", "movement_rules.yaml"))
    suites = load_split_table(_TABLE)
    assert sum(len(s.movements) for s in suites) == 42
    assert sum(len(m.seams) for s in suites for m in s.movements) == 11          # #0474 (the 1007/2 B1 seam removed 2026-09-23)
    assert sum(len(m.dropped_metres) for s in suites for m in s.movements) == 8
    for suite in suites:
        for movement in suite.movements:
            parsed = parse_source_name(output_name(suite, movement), rules=rules)
            assert (parsed.catalog, parsed.number, parsed.ordinal) == (
                "BWV", str(suite.bwv), movement.ordinal), output_name(suite, movement)
