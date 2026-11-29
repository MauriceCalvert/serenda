"""Falsifiable checks for the sinfonia dwell miner (tools/research/mine_sinfonia_dwell.py, finding #0410).

Pure measurement functions on SYNTHETIC voices with hand-computed expected values -- no DB (the
corpus run is the tool's own report). The load-bearing reads are what counts as a HOLD (a long inner
note while BOTH outer voices attack inside it) and the register it keeps against the treble, so the
REJECT halves fix a long note under a silent bass and a keyboard chord tone, neither of which is a
hold, and a pair of holds too far apart to be a step of one line.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.io.corpus_reader import Row  # noqa: E402
import mine_sinfonia_dwell as D  # noqa: E402


def _n(offset: float, midi: int, duration: float) -> Row:
    return Row(offset=offset, midi=midi, duration=duration, track="v", bar=int(offset) + 1,
               beat=1.0, pitch="")


def _voices(*, inner: list[Row], treble: list[Row], bass: list[Row]) -> dict[str, list[Row]]:
    return {"inner": inner, "treble": treble, "bass": bass}


_INNER: list[Row] = [_n(0.0, 60, 0.25), _n(0.25, 62, 0.5), _n(0.75, 64, 0.25)]
_TREBLE: list[Row] = [_n(0.25, 72, 0.25), _n(0.5, 71, 0.25)]
_BASS: list[Row] = [_n(0.25, 48, 0.125), _n(0.375, 50, 0.375)]


def check_a_long_inner_note_under_two_weaving_voices_is_a_hold() -> None:
    holds = D.holds_of(1, _voices(inner=_INNER, treble=_TREBLE, bass=_BASS), 0.25)
    assert [h.pitch for h in holds] == [62]
    (hold,) = holds
    assert hold.above_treble_max == -9          # 62 against 72 then 71: always under the treble
    assert hold.above_share == 0.0
    assert hold.treble_gap_at_onset == 10 and hold.bass_gap_at_onset == 14
    assert hold.approach == 2 and hold.departure == 2
    assert hold.apex_distance == 2              # the inner voice's highest note is 64


def check_a_long_note_under_a_silent_bass_is_not_a_hold() -> None:
    held_bass = [_n(0.0, 48, 1.0)]              # the bass sustains: only ONE voice weaves
    assert D.holds_of(1, _voices(inner=_INNER, treble=_TREBLE, bass=held_bass), 0.25) == []


def check_a_keyboard_chord_tone_is_not_a_hold() -> None:
    chord = [_n(0.0, 60, 0.25), _n(0.25, 62, 0.5), _n(0.25, 55, 0.5), _n(0.75, 64, 0.25)]
    assert D.holds_of(1, _voices(inner=chord, treble=_TREBLE, bass=_BASS), 0.25) == []


def check_a_treble_dipping_under_the_hold_is_measured() -> None:
    dipping = [_n(0.25, 72, 0.25), _n(0.5, 60, 0.25)]   # the second half sits under the held D4
    (hold,) = D.holds_of(1, _voices(inner=_INNER, treble=dipping, bass=_BASS), 0.25)
    assert hold.above_treble_max == 2
    assert hold.above_share == 0.5


def check_successive_holds_beyond_a_bar_are_not_one_line() -> None:
    inner = [_n(0.0, 60, 0.25), _n(0.25, 62, 0.5), _n(0.75, 64, 0.25),
             _n(1.0, 65, 0.25), _n(1.25, 67, 0.5), _n(1.75, 65, 0.25),
             _n(3.0, 60, 0.25), _n(3.25, 55, 0.5), _n(3.75, 57, 0.25)]
    treble = _TREBLE + [_n(1.5, 76, 0.25), _n(3.5, 72, 0.25)]
    bass = _BASS + [_n(1.375, 48, 0.25), _n(3.375, 43, 0.25)]
    holds = D.holds_of(1, _voices(inner=inner, treble=treble, bass=bass), 0.5)
    assert [h.pitch for h in holds] == [62, 67, 55]
    assert D.successive_steps(holds) == [(5, False)]   # 62 -> 67 within a bar; 67 -> 55 is 1.5 bars on
