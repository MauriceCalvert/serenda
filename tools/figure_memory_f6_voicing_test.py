"""F6, the pattern voicing (figure_memory.md sec 2.1): the leading tone, the doublings, completeness, the strand gaps
and their change, and the population F1's regime selects -- each shown REFUSING what it must refuse (E007).

No corpus: hand-built movements and an in-memory tHarmony carrying only the local keys F6 reads.
"""
from __future__ import annotations

import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f6_voicing as f6                # noqa: E402
from figure_memory_corpus import FmActuator, FmMovement, FmNote, PopulationRead   # noqa: E402
from figure_memory_f1_units import bar_units         # noqa: E402
from nvoice_chord_window import ChordWindow, chord_window   # noqa: E402
from nvoice_movement_key import MovementKey          # noqa: E402

_TICKS = 1920
C_MAJOR = frozenset({0, 4, 7})
C, G, B_DIM, A_MIN = (chord_window(0.0, 1.0, 0, "major"), chord_window(1.0, 1.0, 7, "major"),
                      chord_window(2.0, 1.0, 11, "diminished"), chord_window(3.0, 1.0, 9, "minor"))
G_FIRST = chord_window(0.0, 1.0, 7, "major")    # G major in a movement's first bar


def _mv(*bars: Sequence[int], number: str = "1") -> FmMovement:
    """One actuator striking bars[b] in eighths from bar b's barline (4/4, a bar one whole note)."""
    notes = tuple(FmNote(actuator=1, onset_tick=round((b + i / 8) * _TICKS), offset=b + i / 8, bar=b + 1, in_bar=i / 8,
                         midi=p, duration=0.125, duration_doubt=False, gate=0.1)
                  for b, bar in enumerate(bars) for i, p in enumerate(bar))
    return FmMovement(key=MovementKey("BWV", number, 1), movement_id=int(number), metre=(4, 4), bar_len=1.0,
                      n_bars=len(bars), actuators=(FmActuator(ordinal=1, notes=notes, double_stops=0, widest=1),))


def _table(m: FmMovement, windows: tuple[ChordWindow, ...], leading: Sequence[int]) -> dict[str, object]:
    return f6.voicing_table(f6.voicing_tally(bar_units(m, windows, 1), windows, leading))


def check_the_leading_tone_is_a_semitone_under_the_local_tonic() -> None:
    assert [f6.leading_tone(k, "fixture") for k in ("C major", "F# minor", "A# major", "C minor")] == [11, 5, 9, 11]


@pytest.mark.parametrize("key", ["Fm", "C dorian", " major", "H major"])
def check_a_malformed_local_key_is_refused(key: str) -> None:
    with pytest.raises(AssertionError):
        f6.leading_tone(key, "fixture")


def _conn(movement: int, keys: Sequence[tuple[float, str]]) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tHarmony (movement INTEGER, onset REAL, local_key TEXT)")
    conn.executemany("INSERT INTO tHarmony VALUES (?, ?, ?)", [(movement, o, k) for o, k in keys])
    return conn


def check_local_keys_misaligned_with_the_windows_are_refused() -> None:
    m = _mv([60, 64, 67], [67, 71, 74])
    assert f6.leading_tones(_conn(1, [(0.0, "C major"), (1.0, "G major")]), m, (C, G)) == (11, 6)
    with pytest.raises(AssertionError, match="do not align"):
        f6.leading_tones(_conn(1, [(0.0, "C major"), (1.5, "G major")]), m, (C, G))


def check_strand_gaps_count_chord_tones() -> None:
    assert f6.strand_gaps([48, 55, 64, 72], C_MAJOR) == [2, 2, 2]
    assert f6.strand_gaps([60, 62, 64, 67], C_MAJOR) == [1, 1], "a non-chord tone is no strand"
    assert f6.strand_gaps([60], C_MAJOR) == []


def check_a_leading_tone_is_doubled_only_when_struck_at_two_pitches() -> None:
    twice = _table(_mv([55, 59, 62, 71]), (G_FIRST,), (11,))["doubled_leading_tone"]
    once = _table(_mv([55, 59, 62, 67]), (G_FIRST,), (11,))["doubled_leading_tone"]
    absent = _table(_mv([48, 60, 64, 67, 72]), (C,), (11,))["doubled_leading_tone"]
    assert (twice["hit"], twice["n"], once["hit"], once["n"], absent["n"]) == (1, 1, 0, 1, 0)


def check_a_diminished_fifth_is_read_only_on_a_diminished_triad() -> None:
    windows = (C, G, B_DIM, A_MIN)
    m = _mv([60, 64, 67], [55, 59, 62], [59, 62, 65, 77], [57, 60, 64, 76])
    got = _table(m, windows, (11, 11, 11, 11))["doubled_diminished_fifth"]
    assert (got["hit"], got["n"]) == (1, 1)


def check_completeness_needs_every_triad_member_struck() -> None:
    got = _table(_mv([60, 64, 72], [55, 59, 62]), (C, G), (11, 11))["complete"]
    assert (got["hit"], got["n"]) == (1, 2)


def check_a_gap_change_pairs_equal_strand_counts_and_counts_a_changed_count_apart() -> None:
    windows = (C, chord_window(1.0, 1.0, 0, "major"), chord_window(2.0, 1.0, 0, "major"))
    table = _table(_mv([60, 64, 67], [60, 67, 72], [48, 60, 64, 67]), windows, (11, 11, 11))
    assert table["strand_gaps"]["counts"] == {1: 5, 2: 1, 3: 1}
    assert table["gap_change"] == {"pairs": 2, "count_changed": 1, "counts": {0: 1, 1: 1}}


def check_a_bar_without_one_covering_chord_is_not_read() -> None:
    split = (chord_window(0.0, 0.5, 0, "major"), chord_window(0.5, 0.5, 7, "major"))
    assert _table(_mv([60, 64, 67, 71]), split, (11, 11))["units"] == 0


@dataclass(frozen=True)
class _Corpus:
    conn: sqlite3.Connection
    population_read: PopulationRead
    windows: tuple[ChordWindow, ...]

    def population(self, name: str) -> PopulationRead:
        return self.population_read

    def harmony(self, movement: FmMovement) -> tuple[ChordWindow, ...]:
        return self.windows


def check_f6_reads_the_pattern_regime_only_and_reports_a_design_member_it_lacks() -> None:
    pattern = _mv([60, 64, 67], [62, 65, 69], [59, 62, 67], number="846")
    running = _mv([60, 62, 64], [72, 67], [60], number="850")
    conn = _conn(846, [(0.0, "C major"), (1.0, "C major"), (2.0, "C major")])
    conn.executemany("INSERT INTO tHarmony VALUES (850, ?, 'C major')", [(0.0,), (1.0,), (2.0,)])
    windows = (C, chord_window(1.0, 1.0, 2, "minor"), chord_window(2.0, 1.0, 7, "major"))
    corpus = _Corpus(conn, PopulationRead("m1_carry", ("metre_change",), (pattern, running), ()), windows)
    result = f6.measure(corpus=corpus, registration={"populations": {"read": "m1_carry"}, "registration": "none"})
    assert [(r["movement"][1], r["unit"]) for r in result.artefact["rows"]] == [("846", "bar"), ("846", "window")]
    assert result.artefact["summary"]["regimes"]["running"] == [["BWV", "850", 1]]
    (check,) = result.checks
    assert not check.ok and not check.stop and "holds ['846']" in check.detail
