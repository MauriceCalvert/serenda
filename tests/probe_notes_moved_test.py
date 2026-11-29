"""The E011 screen (tools/research/probe_notes_moved.py) counts the notes MOVED as the larger of the notes the
after-piece no longer sounds and the notes it newly sounds -- (onset, pitch, voice) as a multiset --
never by row position.

The REJECT halves are the cases that made it wrong: one note inserted early misaligned every later row,
and the row-by-row MIDI comparison read a two-bar change as two-thirds of the piece; and an ADDITIVE
change (G3d's grip tones beside an unchanged line, design S7.6) read 0 moved -- "revert it".
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import probe_notes_moved as P  # noqa: E402

_HEAD = "offset,midi,duration,track,bar,beat,pitch\n"


def _write(path: Path, rows: list[tuple[str, int, int]]) -> Path:
    path.write_text(_HEAD + "".join(f"{o},{m},0.25,{t},1,1.00,X\n" for o, m, t in rows),
                    encoding="utf-8")
    return path


def check_an_inserted_note_moves_itself_and_nothing_after_it(tmp_path: Path) -> None:
    rows = [("0", 60, 0), ("0.25", 62, 0), ("0.5", 64, 0), ("0.75", 65, 0)]
    before = _write(tmp_path / "a.note", rows)
    after = _write(tmp_path / "b.note", rows[:1] + [("0.125", 61, 0)] + rows[1:])
    assert P.compare(before=before, after=after) == (1, 4, False)


def check_an_additions_only_change_does_not_read_zero_moved(tmp_path: Path) -> None:
    # Grip tones added beside an unchanged line: nothing removed, three notes added.
    rows = [("0", 72, 0), ("0.25", 74, 0), ("0.5", 76, 0), ("0", 48, 1)]
    before = _write(tmp_path / "a.note", rows)
    after = _write(tmp_path / "b.note", rows + [("0", 69, 0), ("0.5", 72, 0), ("0", 55, 1)])
    assert P.compare(before=before, after=after) == (3, 4, False)


def check_a_changed_pitch_and_a_changed_voice_each_move_one_note(tmp_path: Path) -> None:
    rows = [("0", 60, 0), ("0.25", 62, 0), ("0.5", 64, 1)]
    before = _write(tmp_path / "a.note", rows)
    after = _write(tmp_path / "b.note", [("0", 60, 0), ("0.25", 63, 0), ("0.5", 64, 2)])
    assert P.compare(before=before, after=after) == (2, 3, True)


def check_a_repeated_note_is_counted_as_often_as_it_sounds(tmp_path: Path) -> None:
    before = _write(tmp_path / "a.note", [("0", 60, 0), ("0", 60, 0)])
    after = _write(tmp_path / "b.note", [("0", 60, 0)])
    assert P.compare(before=before, after=after) == (1, 2, False)
