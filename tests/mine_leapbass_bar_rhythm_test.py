"""The leaping-bass bar mine (tools/mine_leapbass_bar_rhythm.py, design_c3.md S6.1, S12).

Pure measurement on SYNTHETIC streams with hand-computed expected units -- no DB (the corpus run is the tool's own
report). The load-bearing reads are the ones the critics corrected: a note of doubtful length keeps its onset and is
never called detached; a bar with a bass onset off the 16th grid is refused AND counted, never skipped silently; the
contour is the move from the previous bass onset's lowest pitch; and the artefact carries its corpus stamp.
"""
import json
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import mine_leapbass_bar_rhythm as M  # noqa: E402
from planner.leapbass_table import load_leapbass_table  # noqa: E402

_BASS: int = 1
_FIGURE: int = 2


def _figure(bars: int) -> list:
    """A running 16th figure over *bars* 4/4 bars, high above the bass."""
    return [(F(k, 16), F(1, 16), 72 + k % 5) for k in range(16 * bars)]


def _acts(bass: list) -> dict:
    return {_BASS: sorted(bass, key=lambda r: (r[0], r[2])), _FIGURE: _figure(2)}


# Bar 1: four crotchet-spaced strikes. The second's length is DOUBTFUL (None); the third, an 8th long before a
# strike a crotchet later, is detached. Pitches 40 45 43 47 (the second onset doubled an octave up at 57).
_BAR1: list = [(F(0), F(1, 4), 40), (F(1, 4), None, 45), (F(1, 4), None, 57), (F(1, 2), F(1, 8), 43),
               (F(3, 4), F(1, 4), 47)]


def check_a_running_bar_yields_its_units_with_slots_flags_and_contour() -> None:
    census: Counter = Counter()
    units = M.units_of(_acts(_BAR1), 4, 4, census)
    whole = [(0, False, None), (4, False, 5), (8, True, -2), (12, False, 4)]
    assert units["4/4"] == [whole]
    assert units["2/4"] == [whole[:2], [(0, True, -2), (4, False, 4)]]
    assert census["bars_kept"] == 1


def check_a_doubtful_length_onset_is_kept_and_never_detached() -> None:
    """Must-reject: dropping the doubtful note's onset (the C2 reading's `Duration IS NOT NULL`)."""
    census: Counter = Counter()
    (unit,) = M.units_of(_acts(_BAR1), 4, 4, census)["4/4"]
    assert (4, False, 5) in unit
    assert census["onsets_doubtful_length"] == 1
    known = [(F(0), F(1, 4), 40), (F(1, 4), F(1, 8), 45), (F(1, 2), F(1, 8), 43), (F(3, 4), F(1, 4), 47)]
    (same,) = M.units_of(_acts(known), 4, 4, Counter())["4/4"]
    assert (4, True, 5) in same            # the same onset with a stated short length IS detached


def check_an_off_grid_bar_is_refused_and_counted() -> None:
    """Must-reject: an off-grid onset skipped silently while its bar is kept."""
    off = [(F(1), F(3, 32), 41), (F(1) + F(3, 32), F(1, 4), 44), (F(3, 2), F(1, 4), 46)]
    census: Counter = Counter()
    units = M.units_of(_acts(_BAR1 + off), 4, 4, census)
    assert census["bars_refused_off_grid"] == 1 and census["bars_kept"] == 1
    assert len(units["4/4"]) == 1          # bar 2 is not a unit, not even a partial one


def check_a_bar_whose_bass_runs_with_the_figure_is_not_a_unit() -> None:
    lockstep = [(F(k, 16), F(1, 16), 40 + k % 3) for k in range(16)]
    census: Counter = Counter()
    assert M.units_of(_acts(lockstep), 4, 4, census) == {}
    assert census["bars_kept"] == 0 and census["bars_refused_off_grid"] == 0


def check_a_one_actuator_movement_is_counted() -> None:
    census: Counter = Counter()
    assert M.units_of({_BASS: _BAR1}, 4, 4, census) == {}
    assert census["movements_one_actuator"] == 1


def check_a_compound_bar_splits_into_compound_units() -> None:
    """12/8 halves serve 6/8; no 3/8 unit (a different beat)."""
    figure = [(F(k, 16), F(1, 16), 72) for k in range(24)]
    bass = [(F(0), F(3, 8), 40), (F(3, 8), F(3, 8), 43), (F(3, 4), F(3, 8), 45), (F(9, 8), F(3, 8), 47)]
    units = M.units_of({_BASS: bass, _FIGURE: figure}, 12, 8, Counter())
    assert sorted(units) == ["12/8", "6/8"]
    assert units["6/8"] == [[(0, False, None), (6, False, 3)], [(0, False, 2), (6, False, 2)]]


def check_the_artefact_carries_its_corpus_stamp_and_loads(tmp_path: Path) -> None:
    stamp = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@2026-09-21"]}
    models = {"PRAE:921.1": {"group": "PRAE", "metre": [4, 4], "units": M.units_of(_acts(_BAR1), 4, 4, Counter())}}
    text = M.emit(models=models, census=Counter(bars_kept=1), stamp_json=json.dumps(stamp),
                  floor_exceptions={"6/8": "operator-ruling-test"})
    raw = yaml.safe_load(text)
    assert raw["meta"]["corpus"] == stamp and raw["meta"]["census"] == {"bars_kept": 1}
    assert raw["floor_exceptions"] == {"6/8": "operator-ruling-test"}
    path = tmp_path / "leapbass_bar_rhythm.yaml"
    path.write_text(text, encoding="utf-8")
    table = load_leapbass_table(path=path)
    assert [n for n, _u in table.models] == ["PRAE:921.1"]
    unstamped = text.replace(f"  corpus: {json.dumps(stamp)}\n", "")
    assert unstamped != text
    path.write_text(unstamped, encoding="utf-8")
    with pytest.raises(AssertionError):
        load_leapbass_table(path=path)


def check_a_movement_two_groups_name_counts_once_under_the_first_group() -> None:
    """Must-reject: the same movement admitted twice (the scratch reading's 899 / 927 / 937)."""
    units = M.units_of(_acts(_BAR1), 4, 4, Counter())
    models: dict = {}
    kept: dict = {}
    assert M.admit(models=models, kept=kept, group="FD", movement="899.1", metre=[4, 4], units=units)
    assert not M.admit(models=models, kept=kept, group="PF", movement="899.1", metre=[4, 4], units=units)
    assert list(models) == ["FD:899.1"]


def check_a_movement_reading_differently_under_two_groups_is_refused() -> None:
    units = M.units_of(_acts(_BAR1), 4, 4, Counter())
    models: dict = {}
    kept: dict = {}
    M.admit(models=models, kept=kept, group="FD", movement="899.1", metre=[4, 4], units=units)
    with pytest.raises(AssertionError, match="one movement"):
        M.admit(models=models, kept=kept, group="PF", movement="899.1", metre=[4, 4], units={"4/4": [[]]})
    M.admit(models=models, kept=kept, group="FD", movement="900.1", metre=[4, 4], units={})
    with pytest.raises(AssertionError, match="one movement"):
        M.admit(models=models, kept=kept, group="PF", movement="900.1", metre=[4, 4], units=units)


def check_the_groups_are_taken_in_sorted_name_order() -> None:
    """The first group by NAME keeps a shared movement: FD before PF and PRAE."""
    assert sorted(M._GROUPS)[:3] == ["FD", "PF", "PRAE"]
    assert "899" in M._GROUPS["FD"] and "899" in M._GROUPS["PF"]


def check_a_floor_exception_argument_is_parsed_and_a_malformed_one_refused() -> None:
    assert M.floor_exceptions_of(["--floor-exception", "6/8=ruling-x"]) == {"6/8": "ruling-x"}
    assert M.floor_exceptions_of([]) == {}
    with pytest.raises(AssertionError):
        M.floor_exceptions_of(["--floor-exception", "6/8"])
    with pytest.raises(AssertionError):
        M.floor_exceptions_of(["--floor-exception"])
