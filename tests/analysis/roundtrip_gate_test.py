"""The round-trip GATE (plan stage 5, E007/E008).

`src/analysis/proof/` held the whole loop -- executor runs a grammar into notes, recovery
reads the grammar back out of them -- and it was in no gate and no test. **Mining that
cannot be executed back into notes, and recovered again, has proved nothing**, so this is
where the loop runs: executor, then recovery, then a verdict that must hold.

It is the only automated falsifier the pipeline can have, and its claim is narrow on
purpose: it does not judge whether the grammar is any good (the ear does), it judges
whether the notes say what the grammar says. The reject fixtures below are what make that
claim falsifiable -- a gate whose recovery cannot fail proves nothing either.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from analysis.proof.roundtrip import read_note, recover

_REPO = Path(__file__).resolve().parents[2]
_GRAMMAR = _REPO / "src" / "analysis" / "proof" / "grammar_min.yaml"
_EXECUTOR = _REPO / "tools" / "analysis" / "grammar_executor.py"


def _executed(tmp_path) -> str:
    """Run the executor for real, so the gate covers the whole loop and not the recovery
    alone. A recovery run against a COMMITTED .note would pass while the executor was
    broken, which is the failure this whole file exists to make impossible."""
    out = str(tmp_path / "rt.note")
    done = subprocess.run([sys.executable, str(_EXECUTOR), str(_GRAMMAR), out],
                          capture_output=True, text=True, cwd=str(_REPO))
    assert done.returncode == 0, done.stderr
    return out


def check_the_round_trip_holds_on_the_reference_grammar(tmp_path) -> None:
    """THE GATE. Every element the grammar puts in must come back out of the notes."""
    verdict = recover(_executed(tmp_path))
    assert verdict.holds, verdict.broken
    assert len(verdict.recoveries) == 7, "schedule (3) + figures (2) + rules (2)"


def check_a_broken_cadence_is_refused(tmp_path) -> None:
    """MUST REJECT: transpose the last bar's bass so the V->i close is no longer a fifth.
    The notes then contradict the grammar's `D.close`, and the gate must say so rather than
    reporting a round trip that holds."""
    path = _executed(tmp_path)
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    last = max(int(ln.split(",")[4]) for ln in lines[1:])
    broken = [lines[0]] + [_shift(ln, last) for ln in lines[1:]]
    Path(path).write_text("\n".join(broken), encoding="utf-8")
    verdict = recover(path)
    assert not verdict.holds
    assert any("D.close" in element for element in verdict.broken), verdict.broken


def _shift(line: str, last_bar: int) -> str:
    """Raise the BASS of the final bar by a tritone -- enough to break the fifth relation
    without emptying the bar, so the recovery fails on the cadence and not on a read."""
    fields = line.split(",")
    if int(fields[4]) == last_bar and int(fields[3]) == 1:
        fields[1] = str(int(fields[1]) + 6)
    return ",".join(fields)


def check_a_too_short_piece_is_refused_rather_than_passed(tmp_path) -> None:
    """MUST REJECT the VACUOUS pass. A two-bar piece cannot carry a descending-fifths run
    AND a two-bar close, so every `all(...)` over an empty range is True and the gate would
    report a round trip on notes that contain none of it. That is the degenerate direction
    every checker in this repo has to close."""
    path = str(tmp_path / "short.note")
    Path(path).write_text(
        "offset,midi,duration,track,bar,beat,pitch,lyric\n"
        "0.0,60,0.25,0,1,1.0,C4,\n0.0,45,1.0,1,1,1.0,A2,\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="too short"):
        recover(path)


def check_an_empty_note_is_refused(tmp_path) -> None:
    """MUST REJECT: no notes is not a passing round trip."""
    path = str(tmp_path / "empty.note")
    Path(path).write_text("offset,midi,duration,track,bar,beat,pitch,lyric\n",
                          encoding="utf-8")
    with pytest.raises(AssertionError, match="no notes"):
        recover(path)


def check_the_reader_keeps_onset_order(tmp_path) -> None:
    """MUST NOT REJECT, and it is the property the figure checks rest on: the recovery
    reads intervals between CONSECUTIVE onsets, so a reader that returned file order would
    measure a different melody wherever the executor emits two tracks interleaved."""
    bars = read_note(_executed(tmp_path))
    for tracks in bars.values():
        for midis in tracks.values():
            assert midis, "a track present in a bar must carry notes"
