"""The spin parser (analysis.device.spin_parse and its operation modules; subject_quality_first.md P4).

HAND-LABELLED FIXTURES. Each subject below is J.S. Bach's, read from canonical.db by the voice-faithful
opening reader (analysis.device.extract_subject_openings: the imitated part's single line up to the answer's
first onset, 16 notes at most), written as diatonic positions in C major / A minor letters (C = 0, so a
minor subject's tonic A is 5). BWV 849 and 857's fugues are refused by the plodding gate, so their lines were
read from the same subject part with the gate bypassed. Each chain was labelled BY HAND from the notes,
BEFORE the parser was run, by the operation definitions in the module docstrings: the fewest, most specific operations
covering the continuation after a 3-note head, a note no operation holds left OTHER. A mismatch is a parser bug,
never a threshold. The labeller's reading of each line is in its comment (the subject's own key).

Every other check is a property or a must-reject fixture (E007); none compares with past output (E008).
"""
from __future__ import annotations

from fractions import Fraction

import pytest
import yaml

from analysis.device.spin_census import census_of, emit_spin
from analysis.device.spin_census_params import SpinSubject
from analysis.device.spin_parse import OTHER, Segment, merged, parse
from analysis.device.spin_parse_figures import chord_of
from common.constants import SPIN_OPERATIONS
from counterpoint.spin_table import SpinTable
from counterpoint.subject_heads_library import HEAD_LENGTHS

_H: int = 3

# (label, levels, raw segmentation as (operation, notes), chain)
_BACH: tuple[tuple[str, tuple[int, ...], tuple[tuple[str, int], ...], tuple[str, ...]], ...] = (
    # C D E | F D: a skip then a step, no operation | E C G: a broken C triad, turning.
    ("BWV 772", (0, 1, 2, 3, 1, 2, 0, 4), ((OTHER, 1), (OTHER, 1), ("arp", 3)), ("arp",)),
    # C B C | D | Eb down a sixth to G, then G Ab Bb stepping back up | Ab F F': a broken iv |
    # Eb D C B: a run down | Ab': the leap to the answer.
    ("BWV 773", (5, 4, 5, 6, 7, 2, 3, 4, 3, 1, 8, 7, 6, 5, 4, 10),
     ((OTHER, 1), ("leap_fill", 4), ("arp", 3), ("run", 4), (OTHER, 1)), ("leap_fill", "arp", "run")),
    # D E F# | E | G F# E D, A G F# E: a falling tetrachord stated twice, a step higher.
    ("BWV 774", (0, 1, 2, 1, 3, 2, 1, 0, 4, 3, 2, 1), ((OTHER, 1), ("seq_new", 8)), ("seq_new",)),
    # D E F | G A Bb: the scale runs on | C# up a seventh to Bb, answered A G F E.
    ("BWV 775", (5, 6, 7, 8, 9, 10, 4, 10, 9, 8, 7, 6), (("run", 3), ("leap_fill", 6)), ("run", "leap_fill")),
    # Eb D Eb | F G Ab | F Eb F: the head a step higher | G Ab Bb | G up to C, answered Bb Ab.
    ("BWV 776", (0, -1, 0, 1, 2, 3, 1, 0, 1, 2, 3, 4, 2, 5, 4, 3),
     (("run", 3), ("seq", 3), ("run", 3), ("leap_fill", 4)), ("run", "seq", "run", "leap_fill")),
    # E D# D | C# B A: the head's falling steps again, entered by the chromatic D to C# (a diatonic unison, so
    # no run continues it) | G# F# G# A G#: a turn | B A: no operation | B G# F#: the head's fall, widened a step.
    ("BWV 777", (0, -1, -2, -2, -3, -4, -5, -6, -5, -4, -5, -3, -4, -3, -5, -6),
     (("seq", 3), ("neigh", 5), (OTHER, 1), (OTHER, 1), ("seq_mod", 3)), ("seq", "neigh", "seq_mod")),
    # B A G | F# G E: no operation (G E B is a broken chord, but E D E covers the tail one point cheaper) |
    # B A B: a neighbour.
    ("BWV 778", (2, 1, 0, -1, 0, -2, 2, 1, 2), ((OTHER, 1), (OTHER, 1), (OTHER, 1), ("neigh", 3)), ("neigh",)),
    # F A F | C F F': a broken F triad.
    ("BWV 779", (0, 2, 0, 4, 0, 7), (("arp", 3),), ("arp",)),
    # C Bb Ab | G | Ab F Db': a broken VI | C Bb Ab: a run | Bb G E: a broken vii.
    ("BWV 780", (2, 1, 0, -1, 0, -2, 3, 2, 1, 0, 1, -1, 4),
     ((OTHER, 1), ("arp", 3), ("run", 3), ("arp", 3)), ("arp", "run", "arp")),
    # G B D | B G D B G G': one broken G triad throughout.
    ("BWV 781", (0, 2, 4, 2, 0, 4, 2, 0, 7), (("arp", 6),), ("arp",)),
    # D E F# | G A Bb | G A G: a neighbour | F# E D | D up to C', answered Bb A G.
    ("BWV 782", (2, 3, 4, 5, 6, 7, 5, 6, 5, 4, 3, 2, 8, 7, 6, 5),
     (("run", 3), ("neigh", 3), ("run", 3), ("leap_fill", 4)), ("run", "neigh", "run", "leap_fill")),
    # A G# A | A | A G# A: the head again in place | A | A B C# B C#: a turn from below | B C# B: the head
    # mirrored. The written-out trill is read in pitch alone, so its last three notes restate the neighbour
    # head. LABEL CORRECTED after the first run: the hand label read "A B C# (run) | B C# B C# B (osc)" and
    # missed that A B C# B C# is a turn5 by the operation's own definition, which covers the same notes one point
    # cheaper; the parser follows the definitions, the labeller's hand DP slipped.
    ("BWV 783", (0, -1, 0, 0, 0, -1, 0, 0, 0, 1, 2, 1, 2, 1, 2, 1),
     ((OTHER, 1), ("seq", 3), (OTHER, 1), ("neigh", 5), ("inv", 3)), ("seq", "neigh", "inv")),
    # E A C | B E B D: a broken V7 | C.
    ("BWV 784", (2, 5, 7, 6, 2, 6, 8, 7), (("arp", 4), (OTHER, 1)), ("arp",)),
    # Bb C D | C | Bb F D Bb' F D: a broken I | F Eb D Eb F: a turn | Bb.
    ("BWV 785", (0, 1, 2, 1, 0, 4, 2, 7, 4, 2, 4, 3, 2, 3, 4, 0),
     ((OTHER, 1), ("arp", 6), ("neigh", 5), (OTHER, 1)), ("arp", "neigh")),
    # B A# B | F# | A G A G: the ornament, two pitches alternating | F# B F#: a broken i | G F# G F# E: a turn.
    ("BWV 786", (5, 4, 5, 2, 4, 3, 4, 3, 2, 5, 2, 3, 2, 3, 2, 1),
     ((OTHER, 1), ("osc", 4), ("arp", 3), ("neigh", 5)), ("osc", "arp", "neigh")),
    # C D E | F G F E: a turn | A D: two leaps, no operation | G A G | F E F: neighbours.
    ("BWV 846", (0, 1, 2, 3, 4, 3, 2, 5, 1, 4, 5, 4, 3, 2, 3),
     (("neigh", 4), (OTHER, 1), (OTHER, 1), ("neigh", 3), ("neigh", 3)), ("neigh",)),
    # C B C | G Ab: no operation | C B C D: a turn | G | C B C D: the turn again | F G.
    ("BWV 847", (5, 4, 5, 2, 3, 5, 4, 5, 6, 2, 5, 4, 5, 6, 1, 2),
     ((OTHER, 1), (OTHER, 1), ("neigh", 4), (OTHER, 1), ("neigh", 4), (OTHER, 1), (OTHER, 1)), ("neigh",)),
    # C# B# E | D#: a one-note continuation holds no operation.
    ("BWV 849", (5, 4, 7, 6), ((OTHER, 1),), ()),
    # D E F | G E: no operation | F D C#: the mirrored head, its first step widened | D up to Bb, answered A G |
    # A G A G: the written-out trill.
    ("BWV 851", (5, 6, 7, 8, 6, 7, 5, 4, 5, 10, 9, 8, 9, 8, 9, 8),
     ((OTHER, 1), (OTHER, 1), ("seq_mod", 3), ("leap_fill", 4), ("osc", 4)), ("seq_mod", "leap_fill", "osc")),
    # C Db C | B E F Bb A: chromatic leaps, no operation | Ab G F: a run | F G.
    ("BWV 857", (2, 3, 2, 1, 4, 5, 1, 0, 0, -1, -2, -2, -1),
     ((OTHER, 1),) * 5 + (("run", 3), (OTHER, 1), (OTHER, 1)), ("run",)),
    # D Eb G | F# G A: a run | Bb C Bb A Bb: a turn.
    ("BWV 861", (2, 3, -2, -3, -2, -1, 0, 1, 0, -1, 0), (("run", 3), ("neigh", 5)), ("run", "neigh")),
)


def _raw(segments: list[Segment]) -> tuple[tuple[str, int], ...]:
    return tuple((s.kind, s.last - s.first + 1) for s in segments)


@pytest.mark.parametrize("label, levels, raw, chain", _BACH, ids=[row[0] for row in _BACH])
def check_bach_parses_to_the_hand_labelled_chain(label: str, levels: tuple[int, ...],
                                                 raw: tuple[tuple[str, int], ...], chain: tuple[str, ...]) -> None:
    segments = parse(levels, _H)
    assert _raw(segments) == raw, f"{label}: parsed {_raw(segments)}, labelled {raw}"
    assert tuple(merged(segments)) == chain


def _segment(label: str, kind: str) -> Segment:
    levels = next(row[1] for row in _BACH if row[0] == label)
    return next(s for s in parse(levels, _H) if s.kind == kind)


def check_hand_labelled_parameters() -> None:
    """The labeller's parameters for the operations whose reading hangs on one: where a restatement lands, what
    a chord is, which way a leap goes."""
    assert _segment("BWV 774", "seq_new").params == {"length": 3, "step": 1, "statements": 2, "kind": "run"}
    assert _segment("BWV 776", "seq").params == {"statements": 1, "step": 1}
    assert _segment("BWV 777", "seq").params == {"statements": 1, "step": -2}
    assert _segment("BWV 783", "seq").params == {"statements": 1, "step": 0}
    assert _segment("BWV 784", "arp").params == {"length": 4, "shape": "turning", "root": 2, "quality": "seventh"}
    assert _segment("BWV 775", "leap_fill").params == {"leap": 6, "direction": "up", "fill": 4, "at": "inside"}
    assert _segment("BWV 773", "leap_fill").params == {"leap": 5, "direction": "down", "fill": 2, "at": "inside"}
    assert _segment("BWV 785", "neigh").params == {"form": "turn5", "direction": "down"}
    assert _segment("BWV 786", "osc").params == {"form": "alternation", "length": 4}
    assert _segment("BWV 851", "seq_mod").params == {"of": "inv", "how": "one"}


# ---- MUST-REJECT ----

def check_a_run_continuing_the_heads_steps_is_a_run_never_a_restatement() -> None:
    """C D E F G A: the head's cell [1, 1] restated by F G A, but the seam E-F continues the run."""
    segments = parse((0, 1, 2, 3, 4, 5), _H)
    assert [s.kind for s in segments] == ["run"]


def check_a_cell_holding_a_unison_is_never_a_fresh_sequence() -> None:
    """E F F then G A A would be the cell [1, 0] stated twice a third apart; a cell with a zero is no
    fresh cell."""
    assert all(s.kind != "seq_new" for s in parse((0, 4, 2, 2, 3, 3, 4, 5, 5), _H))


def check_a_b_a_b_is_an_alternation() -> None:
    segments = parse((0, 2, 4, 3, 4, 3, 4), _H)
    assert [(s.kind, s.params.get("form")) for s in segments] == [("osc", "alternation")]


def check_a_fourth_answered_by_a_leap_is_no_leap_fill() -> None:
    """E up a fourth to A, then back down a fourth: the leap is answered by a leap, not by steps."""
    assert all(s.kind != "leap_fill" for s in parse((0, 1, 2, 5, 2, 0), _H))


def check_a_figure_spanning_two_chords_is_never_an_arpeggio() -> None:
    """C F B (0, 3, 6): a fourth and a fourth, which no diatonic triad or seventh holds. The design's own
    example, (0, 2, 5), is C E A: the first-inversion vi triad, a broken chord Bach writes."""
    assert chord_of((0, 3, 6)) is None
    assert all(s.kind != "arp" for s in parse((0, 1, 2, 0, 3, 6), _H))
    assert chord_of((0, 2, 5)) == (5, "triad")


def check_a_chord_is_named_by_its_sounding_root() -> None:
    assert chord_of((2, 4)) == (2, "triad")         # E G: E minor, whose root sounds
    assert chord_of((0, 6)) == (0, "seventh")       # C B: no triad holds a seventh
    assert chord_of((4, 1, 3, 6)) == (4, "seventh")  # G D F B: the dominant seventh


def check_a_pedal_needs_two_moving_pitches_a_third_away_and_three_strikes() -> None:
    """G struck under B, C and D (moving up) is a pedal; G under A, A (one moving pitch) is an alternation's
    kin, never a pedal."""
    pedal = [s for s in parse((0, 2, 4, 4, 6, 4, 7, 4, 8), _H) if s.kind == "osc"]
    assert [(s.params["form"], s.params["direction"], s.params["length"]) for s in pedal] == [("pedal", "up", 6)]
    assert all(s.params.get("form") != "pedal" for s in parse((0, 2, 4, 4, 6, 4, 6, 4), _H))


def check_a_turn_about_a_note_is_never_a_pedal() -> None:
    """Bb C Bb A Bb strikes Bb three times, but C and A are its neighbours: a turn (BWV 861's tail)."""
    segments = parse((2, 3, -2, -3, -2, -1, 0, 1, 0, -1, 0), _H)
    assert [(s.kind, s.params.get("form")) for s in segments][-1] == ("neigh", "turn5")


def check_a_restatement_is_scaled_only_by_doubling() -> None:
    """The neighbour head A G A: E A E (its mirror x3) is no seq_mod; E G E (its mirror doubled) is."""
    assert all(s.kind != "seq_mod" for s in parse((5, 4, 5, 2, 5, 2), _H))
    assert [s.kind for s in parse((5, 4, 5, 2, 4, 2), _H)] == ["seq_mod"]


# ---- the census, over the hand-labelled subjects (properties, not numbers) ----
# Twenty-one subjects are no representative table (at h = 4 the head's only restatement enters by BWV 777's
# chromatic unison, which the loader rightly refuses to offer), so these read the census itself and its YAML;
# the loader's own refusals are tests/counterpoint/spin_table_test.py's.

def _census() -> dict[int, dict]:
    subjects = [SpinSubject(levels=levels, values=tuple(Fraction(1, 16) for _ in levels), tonic=0)
                for _, levels, _, _ in _BACH]
    return {h: census_of(subjects, h) for h in HEAD_LENGTHS}


def check_the_census_yaml_reads_back_as_the_census() -> None:
    census = _census()
    text = emit_spin(census=census, header=("# fixture",), meta=("  fixture: true",))
    assert yaml.safe_load(text)["spin"] == census
    assert "[" not in text and "bigram" not in text and "transition" not in text
    assert census[_H]["subjects"] == sum(1 for _, levels, _, _ in _BACH if len(levels) >= _H + 3)


def check_each_heads_role_counts_sum_to_its_subjects() -> None:
    """Every subject's chain opens once (only or first) or has no operation; each ends once (only or last)."""
    for table in _census().values():
        roles = table["roles"]
        opens = sum(roles[v]["only"] + roles[v]["first"] for v in SPIN_OPERATIONS)
        ends = sum(roles[v]["only"] + roles[v]["last"] for v in SPIN_OPERATIONS)
        assert opens + table["no_operation"] == table["subjects"] == ends + table["no_operation"]
        assert sum(sum(counts.values()) for counts in table["k"].values()) == table["subjects"]
        assert sum(band["total"] for band in table["hold"].values()) == table["subjects"]
        assert set(roles) == set(table["entry"]) == set(SPIN_OPERATIONS)


def check_the_unison_entry_is_measured_and_never_offered() -> None:
    """BWV 777's head restatement enters on a (chromatic) unison: the census keeps it; the loader's drawable
    entries drop it."""
    census = _census()[_H]
    assert census["entry"]["seq"].get(0, 0) > 0
    table = SpinTable(subjects=0, no_operation=0, roles={}, k={}, entry=census["entry"], params={}, rhythm_kept={},
                      hold={}, hold_role={}, hold_operation={})
    assert all(0 not in table.entries(operation) for operation in SPIN_OPERATIONS)
    assert table.entries("seq") == {k: n for k, n in census["entry"]["seq"].items() if k != 0}
