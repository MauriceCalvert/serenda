"""F8, RUB (figure_memory.md sec 2.1 F8): each class shown on a hand-built movement whose answer is known, and each
shown REFUSING what it must refuse (E007) -- a chord's own seventh taxed as a rub, a semitone counted without the
root under it, a withheld root guessed, an off-beat note on the beat grid, a movement that is not two actuators.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f8_rub as f8                     # noqa: E402
from corpus.tools.canonical.interpret_chords import chord_pcs   # noqa: E402
from figure_memory_corpus import FmMovement, PopulationRead     # noqa: E402
from figure_memory_f2_opening_test import bars, bass_bar, movement, note, runner_bar   # noqa: E402
from nvoice_chord_window import ChordWindow                     # noqa: E402

_C = 0
# C major, with a C-sharp on beat 2 (0.25): the one rub, over the bass's sounding C
_RUB_BAR = [72, 76, 73, 79, 72, 76, 79, 84]


def _counts(m: FmMovement, windows: tuple[ChordWindow, ...], source: str = "non_circular") -> dict[str, dict]:
    got = f8.rub_counts(m, windows)[source]
    return {g: {k: v for k, v in got[g].items() if v} for g in f8.GRIDS}


def check_a_semitone_off_the_root_rubs_only_over_the_sounding_root() -> None:
    windows = bars([(_C, "major")])
    over_c = _counts(movement(runner_bar(1, _RUB_BAR), bass_bar(1, 48)), windows)
    assert over_c == {"beat": {"chord_tone": 3, "rub": 1}, "subdivision": {"chord_tone": 7, "rub": 1}}
    over_d = _counts(movement(runner_bar(1, _RUB_BAR), bass_bar(1, 50)), windows)     # reject: no root under it
    assert over_d["beat"] == {"chord_tone": 3, "rub_unsupported": 1}


def check_a_chord_seventh_a_semitone_from_the_root_is_never_a_rub() -> None:
    """B over C is a major seventh, a semitone class from the root -- but in a major-seventh chord it IS the chord."""
    b, bass = note(1, 0.25, 71), [note(2, 0.0, 48, duration=1.0)]
    assert f8.rub_class(b, _C, chord_pcs(_C, "major7"), bass) == "chord_tone"        # reject: taxing the seventh
    assert f8.rub_class(b, _C, chord_pcs(_C, "major"), bass) == "rub"
    assert f8.rub_class(b, None, frozenset(), bass) == "withheld"                    # reject: guessing a root


def check_a_withheld_root_never_rubs() -> None:
    """C and E alone tie C major and A minor, so M3 withholds the root and nothing is classed against a guess;
    tHarmony's circular root (the sensitivity) still reads the bar."""
    m = movement(runner_bar(1, [72, 76] * 4), bass_bar(1, 48))
    windows = bars([(_C, "major")])
    assert _counts(m, windows)["beat"] == {"withheld": 4}
    assert _counts(m, windows, "tharmony")["beat"] == {"chord_tone": 4}


def check_the_grids_read_the_felt_beat_and_refuse_an_off_beat_note() -> None:
    assert f8.grid_units((4, 4)) == {"beat": 0.25, "subdivision": 0.125}
    assert f8.grid_units((6, 8)) == {"beat": 0.375, "subdivision": 0.125}             # a dotted beat, in three
    assert f8.grid_units((3, 8)) == {"beat": 0.125, "subdivision": 0.0625}            # simple triple (#0476)
    assert f8.on_grid(note(1, 0.375, 60, bar_len=0.75), 0.375)
    assert not f8.on_grid(note(1, 0.25, 60, bar_len=0.75), 0.375)                    # reject: off the dotted beat
    assert not f8.on_grid(note(1, 0.0625, 60), 0.125)


def check_a_movement_that_is_not_two_actuators_is_refused() -> None:
    three = movement(runner_bar(1, _RUB_BAR), bass_bar(1, 48), [note(3, 0.0, 60, duration=1.0)])
    with pytest.raises(AssertionError, match="exactly two"):
        f8.rub_counts(three, bars([(_C, "major")]))


class _Stub:
    def __init__(self, m: FmMovement, windows: tuple[ChordWindow, ...]) -> None:
        self.m, self.windows = m, windows

    def population(self, name: str) -> PopulationRead:
        return PopulationRead(name=name, refusing=(), movements=(self.m,), refused=())

    def harmony(self, m: FmMovement) -> tuple[ChordWindow, ...]:
        return self.windows


def check_the_rate_is_per_hundred_grid_notes_with_its_counts_beside_it() -> None:
    m = movement(runner_bar(1, _RUB_BAR), bass_bar(1, 48))
    result = f8.measure(corpus=_Stub(m, bars([(_C, "major")])), registration={"populations": {"read": "prel2fig"}})
    beat = result.artefact["summary"]["by_runner_role"]["upper"]["non_circular"]["beat"]
    assert (beat["grid_notes"], beat["counts"]["rub"], beat["per_100_grid_notes"]) == (4, 1, 25.0)
    assert result.artefact["summary"]["by_runner_role"]["bass"]["non_circular"]["beat"]["per_100_grid_notes"] is None
    assert result.checks == () and result.artefact["rows"][0]["runner_role"] == "upper"
