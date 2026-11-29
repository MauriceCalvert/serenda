"""The capriccio work's FORMATION line (`assembly.work_join._formation`): Bob is told each movement's own formation
with its bars where the movements differ (a woven fugue's four players after the capriccio's one), the shared line
where they agree, and a malformed movement sidecar is refused (toccata_implement.md S4h.2)."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from annotation.formation_line import SEPARATOR
import mido

from assembly.work_join import _formation, _padded
from tools.capriccio_fugue import _FUGUES

_ONE = "formation: tracks 0-3 harpsichord (one player: right hand, either hand, either hand, left hand)"
_WOVEN = "formation: " + SEPARATOR.join((
    "track 0 harpsichord right hand (player 1)", "track 1 harpsichord either hand (player 2)",
    "track 2 harpsichord either hand (player 3)", "track 3 harpsichord left hand (player 4)"))


def _movement(tmp_path: Path, name: str, line: str) -> SimpleNamespace:
    note = tmp_path / f"{name}.note"
    note.write_text("offset,midi,duration,track,bar,beat,pitch\n", encoding="ascii")
    note.with_suffix(".formation").write_text(line + "\n", encoding="utf-8")
    return SimpleNamespace(note_path=note)


def check_shared_line_kept(tmp_path: Path) -> None:
    results = [_movement(tmp_path, "capriccio", _ONE), _movement(tmp_path, "fugue", _ONE)]
    assert _formation(results, starts=[1, 28], last_bar=64) == _ONE


def check_each_movement_named_with_its_bars(tmp_path: Path) -> None:
    results = [_movement(tmp_path, "capriccio", _ONE), _movement(tmp_path, "fugue", _WOVEN)]
    line = _formation(results, starts=[1, 28], last_bar=64)
    assert line == (f"formation: bars 1-27: {_ONE[len('formation: '):]}; "
                    f"bars 28-64: {_WOVEN[len('formation: '):]}")
    assert "\n" not in line, "the sidecar is ONE line (tools/bob_sheet.py refuses another)"


def check_malformed_sidecar_refused(tmp_path: Path) -> None:
    results = [_movement(tmp_path, "capriccio", _ONE), _movement(tmp_path, "fugue", "tracks 0-3 harpsichord")]
    with pytest.raises(AssertionError, match="not a FORMATION sidecar"):
        _formation(results, starts=[1, 28], last_bar=64)


def check_a_three_part_fugue_joins_on_the_works_first_tracks() -> None:
    """toccata.md S6aa: the sinfonia is a woven fugue too, and its fewer tracks are padded silent; never more."""
    assert {"fugue", "sinfonia"} <= _FUGUES      # `fugue` is the four-part woven fugue (its `fugue4` name is retired)
    three = mido.MidiFile()
    three.tracks.extend(mido.MidiTrack() for _ in range(4))
    assert len(_padded(three, tracks=5).tracks) == 5
    with pytest.raises(AssertionError, match="more than the work's"):
        _padded(three, tracks=3)
