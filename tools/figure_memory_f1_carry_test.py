"""F1, carry per carry regime (figure_memory.md sec 2.1): the units, the runner, the probe's statistics, the carry
regime, statistic 12 and the pilot reproduction -- each shown REFUSING what it must refuse (E007).

No corpus: hand-built movements whose statistics are known by construction. The committed registration supplies the
prior and the rule; the pilot's real reproduction is the CLI's stop check over canonical.db.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f1_carry as f1                  # noqa: E402
import figure_memory_registration as fr              # noqa: E402
from figure_memory_corpus import FmActuator, FmMovement, FmNote, PopulationRead   # noqa: E402
from figure_memory_f1_pairs import klass, pattern_of  # noqa: E402
from figure_memory_f1_roots import root_motion, root_table, root_tally   # noqa: E402
from figure_memory_f1_row import mismatches, row_of   # noqa: E402
from figure_memory_f1_texture import tally           # noqa: E402
from figure_memory_f1_units import Tally, bar_units, merged, runner_of, window_units   # noqa: E402
from nvoice_chord_window import ChordWindow, chord_window   # noqa: E402
from nvoice_movement_key import MovementKey          # noqa: E402

_TICKS = 1920    # ticks per whole note in the fixtures
RULE = {"pattern_at_least": 0.2, "unclassified_margin": 0.05}
C, F, G = chord_window(0.0, 1.0, 0, "major"), chord_window(1.0, 1.0, 5, "major"), chord_window(2.0, 1.0, 7, "major")


def _mv(parts: Sequence[Sequence[tuple[float, int]]], *, number: str = "1") -> FmMovement:
    """A 4/4 movement: each actuator a list of (offset in whole notes, midi), bars one whole note long."""
    acts = tuple(FmActuator(ordinal=o, notes=tuple(
        FmNote(actuator=o, onset_tick=round(t * _TICKS), offset=t, bar=int(t) + 1, in_bar=t - int(t), midi=p,
               duration=0.125, duration_doubt=False, gate=0.1) for t, p in sorted(notes)), double_stops=0, widest=1)
        for o, notes in enumerate(parts, start=1))
    return FmMovement(key=MovementKey("BWV", number, 1), movement_id=1, metre=(4, 4), bar_len=1.0,
                      n_bars=max(n.bar for a in acts for n in a.notes), actuators=acts)


def _bars(*shapes: Sequence[int]) -> list[tuple[float, int]]:
    """One runner: bar b strikes shapes[b] in eighths from the barline."""
    return [(b + i / 8, p) for b, shape in enumerate(shapes) for i, p in enumerate(shape)]


def _regime(*shapes: Sequence[int]) -> str:
    return f1.regime_of(tally(bar_units(_mv([_bars(*shapes)]), (), 1)), RULE, "fixture")


def check_each_move_is_classed_as_the_probe_classed_it() -> None:
    assert [klass(d) for d in (0, 1, -2, 3, 4, 5, -7, 8, 19)] == [
        "hold", "step", "step", "third", "third", "fourth_fifth", "fourth_fifth", "large", "large"]


def check_the_runner_is_the_most_distinct_onsets_and_a_tie_goes_to_the_first_to_sound() -> None:
    bass, run = [(0.0, 48), (0.5, 43)], _bars([60, 64, 67, 72])
    assert runner_of(_mv([bass, run])) == 2
    early, late = [(0.0, 50), (0.5, 52)], [(0.25, 70), (0.75, 72)]
    assert runner_of(_mv([late, early])) == 2 and runner_of(_mv([early, late])) == 1


def check_a_silent_actuator_is_refused_as_a_runner() -> None:
    m = _mv([_bars([60, 64])])
    silent = FmMovement(key=m.key, movement_id=1, metre=(4, 4), bar_len=1.0, n_bars=1,
                        actuators=m.actuators + (FmActuator(ordinal=2, notes=(), double_stops=0, widest=0),))
    with pytest.raises(AssertionError, match="every actuator read must sound"):
        runner_of(silent)


def check_a_bar_has_a_chord_only_where_one_window_covers_it_whole() -> None:
    m = _mv([_bars([60, 64], [65, 69])])
    split = (C, chord_window(1.0, 0.5, 5, "major"), chord_window(1.5, 0.5, 7, "major"))
    assert dict(bar_units(m, split, 1).chords) == {1: 0} and dict(bar_units(m, (C, F), 1).chords) == {1: 0, 2: 1}


def check_a_note_in_no_window_is_counted_outside_never_dropped() -> None:
    units = window_units(_mv([_bars([60, 62, 64, 65, 67, 69, 71, 72])]), (chord_window(0.0, 0.5, 0, "major"),), 1)
    assert len(units.members[0]) == 4 and units.outside == 4
    assert row_of(tally(units))["bars"] == 1 and tally(units).counts["outside"] == 4


def check_the_pattern_classes_are_literal_transposed_shape_same_and_different() -> None:
    def cls(a: list[int], b: list[int]) -> str:
        units = bar_units(_mv([_bars(a, b)]), (), 1)
        return pattern_of(units.members[1], units.members[2], sorted(set(a)), sorted(set(b)))
    assert cls([60, 64, 67], [60, 64, 67]) == "literal"
    assert cls([60, 64, 67], [62, 66, 69]) == "transposed"
    assert cls([60, 64, 67], [62, 65, 69]) == "shape_same"
    assert cls([60, 64, 67], [67, 64, 60]) == "different"
    t = tally(bar_units(_mv([_bars([60, 64, 67], [62, 66, 69])]), (), 1))
    assert (t.counts["pattern:transposed"], t.counts["pattern:shape_same"]) == (1, 1), (
        "a transposed copy is shape_same too")


def check_the_carry_regime_is_the_registered_rule_in_exact_decimals() -> None:
    up, other = [60, 64, 67], ([67, 64, 60], [60, 62], [60, 62, 64, 65])
    assert _regime(up, [62, 65, 69], [60, 62], up, [62, 65, 69]) == f1.PATTERN           # 2 of 4 carried
    assert _regime(up, *other, [72]) == f1.RUNNING                                        # 0 of 4
    assert _regime([62, 65, 69], up, *other) == f1.UNCLASSIFIED                           # 1 of 4 = .25: on the margin
    assert _regime([62, 65, 69], up, *other, [72]) == f1.UNCLASSIFIED                     # 1 of 5 = .20


def check_a_movement_without_a_bar_pair_has_no_regime() -> None:
    with pytest.raises(AssertionError, match="no two adjacent sounding bars"):
        _regime([60, 64, 67])


def check_the_row_is_rounded_as_the_probe_printed() -> None:
    row = row_of(tally(bar_units(_mv([_bars([60, 64, 67], [60, 64, 67], [59, 62])]), (), 1)))
    assert row["mean_struck_pitches"] == 2.67 and row["rank_strands_b4"] == {"n": 0}
    assert row["rank_strands"]["n"] == 3 and row["rank_strands"]["hold"] == 1.0 and row["pattern"]["literal"] == 1
    assert row["running_line"]["median_barline"] == 7.5 and row["running_line"]["barline_ge8"] == 1


def check_the_reproduction_names_each_statistic_that_differs() -> None:
    row = {"bars": 3, "pattern": {"literal": 1, "shape_same": 0}, "rank_strands": {"n": 0}}
    assert mismatches(row, {"bars": 3, "pattern": {"literal": 1}}) == []
    wrong = mismatches(row, {"bars": 4, "pattern": {"literal": 1, "different": 2}, "voice_led": 1})
    assert wrong == ["bars 3 != 4", "pattern.different '<absent>' != 2", "voice_led '<absent>' != 1"]


@dataclass(frozen=True)
class _Corpus:
    population_read: PopulationRead
    windows: tuple[ChordWindow, ...]

    def population(self, name: str) -> PopulationRead:
        return self.population_read

    def harmony(self, movement: FmMovement) -> tuple[ChordWindow, ...]:
        return self.windows


def check_a_pilot_member_not_read_or_not_reproduced_stops_the_run() -> None:
    block = fr.read().items["f1_carry"]
    fake = _mv([_bars([60, 64, 67], [65, 69, 72], [67, 71, 74])], number="846")
    corpus = _Corpus(PopulationRead("m1_pilot", ("metre_change",), (fake,), ()), (C, F, G))
    result = f1.measure(corpus=corpus, registration=block)
    assert len(result.checks) == len(block["prior"]["rows"]) and all(c.stop and not c.ok for c in result.checks)
    assert "bars 3 != 35" in result.checks[0].detail and "not read" in result.checks[1].detail
    assert [r["unit"] for r in result.artefact["rows"]] == ["bar", "window", "bar", "window"]


def check_root_motion_is_the_interval_class_between_roots() -> None:
    got = [root_motion(0, r) for r in (7, 5, 4, 3, 2, 1, 0, 6)] + [root_motion(7, 0)]
    assert got == ["fifth", "fifth", "third", "third", "step", "step", "same", "tritone", "fifth"]


def check_statistic_12_counts_an_unrooted_pair_apart() -> None:
    m = _mv([_bars([60, 64, 67], [60, 65, 69], [59, 62, 67])])
    split = (C, F, chord_window(2.0, 0.5, 7, "major"), chord_window(2.5, 0.5, 7, "dom7"))
    table = root_table(root_tally(bar_units(m, split, 1), split))
    assert (table["pairs"], table["unrooted_pairs"]) == (2, 1)
    fourth = table["by_root_motion"]["fifth"]
    assert fourth["pairs"] == 1 and fourth["rank_strands"]["counts"] == {
        "hold": 1, "step": 2, "third": 0, "fourth_fifth": 0, "large": 0}


def check_tallies_merge_by_adding() -> None:
    a, b = Tally(), Tally()
    a.counts.update({"pairs": 2})
    a.lists["barline"].extend([1, 2])
    b.counts.update({"pairs": 3, "units": 1})
    b.lists["barline"].append(9)
    got = merged((a, b))
    assert got.counts == {"pairs": 5, "units": 1} and got.lists["barline"] == [1, 2, 9] and a.counts["pairs"] == 2
