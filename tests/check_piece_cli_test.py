"""Falsifiable checks for `tools/check_piece_cli.py`: a REQUIRED `--metre N/D` that reaches the
checker, and an exit status that says whether any ERROR was found.

The CLI hard-coded `metre=(4, 4)`, so every metric arm of the checker judged a 3/8 or 6/8 file on
the wrong beats, and it returned `len(faults)` against its own docstring's hard-fault count. Every
fixture is authored here (E008).

REJECT halves (E007): a missing `--metre` and a malformed `4-4` must both be refused -- a CLI that
defaulted the metre, or guessed from a dash, fails them. The metre is observed in what `main` itself
logs: the one pair of fifths is a pair of consecutive BEATS in 3/8 and a pair of consecutive
SUBDIVISIONS in 4/4, so a CLI that parsed `--metre` and still judged 4/4 logs the wrong line. The
status: a warnings-only file exits 0 (a CLI still returning `len(faults)` exits 1), and a file with
an error exits exactly 1 (a CLI returning the error count exits 2 here).

PARITY with the compose gate's reading (G3d design S4.6, S9 row CLI parity): `check_piece` on a gripping piece's
in-memory notes equals `check_piece` on its written `.note` + `.lines` re-read by the CLI, for the CLI's own
arguments. Its REJECT twin: the same `.note` WITHOUT its `.lines` reads a different right-hand line and different
faults -- the sidecar is load-bearing, so a CLI that ignored it fails the parity half.
"""
from pathlib import Path

import pytest

from checker.pair_scope import PAIR_DEFAULT
from checker import piece_checker
from checker.piece_checker import PieceFault
from common.domain import Note
from driver_capability import default_voice_ranges
from tests.note_lines_test import gripping_piece, write_piece
from theory.voice_line import voice_lines
from tools import check_piece_cli

# Prelude Bb_1 bar 6's shape: A5/D3 on beat 2 -> F5/A#2 on beat 3 of 3/8, through G5.
_FIFTHS: str = """offset,midi,duration,track,bar,beat,pitch
0.1250,81,0.0625,0,1,2,A5
0.1875,79,0.0625,0,1,2.5,G5
0.2500,77,0.1250,0,1,3,F5
0.1250,50,0.1250,1,1,2,D3
0.2500,46,0.1250,1,1,3,A#2
"""
# Two notes far below any compass: two `range` ERRORS, and nothing else that could be one.
_OUT_OF_RANGE: str = """offset,midi,duration,track,bar,beat,pitch
0.0000,72,0.2500,0,1,1,C5
0.2500,74,0.2500,0,1,2,D5
0.0000,12,0.2500,1,1,1,C0
0.2500,14,0.2500,1,1,2,D0
"""


def _file(tmp_path: Path, name: str, text: str) -> Path:
    path: Path = tmp_path / name
    path.write_text(text, encoding="ascii")
    return path


def check_a_missing_metre_is_refused(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        check_piece_cli.main(argv=[str(_file(tmp_path, "fifths.note", _FIFTHS))])


def check_a_malformed_metre_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="expected N/D"):
        check_piece_cli.main(argv=["--metre", "4-4", str(_file(tmp_path, "fifths.note", _FIFTHS))])


def check_the_metre_reaches_the_checker(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    path: Path = _file(tmp_path, "fifths.note", _FIFTHS)
    assert check_piece_cli.parse_metre("12/8") == (12, 8)
    with caplog.at_level("INFO"):
        assert check_piece_cli.main(argv=["--metre", "3/8", str(path)]) == 0
    in_3_8: list[str] = [r.getMessage() for r in caplog.records if "metric_parallels" in r.getMessage()]
    caplog.clear()
    with caplog.at_level("INFO"):
        assert check_piece_cli.main(argv=["--metre", "4/4", str(path)]) == 0
    in_4_4: list[str] = [r.getMessage() for r in caplog.records if "metric_parallels" in r.getMessage()]
    assert len(in_3_8) == 1 and "fifths on consecutive beats" in in_3_8[0], in_3_8
    assert len(in_4_4) == 1 and "fifths on consecutive subdivisions" in in_4_4[0], in_4_4


def check_the_status_says_whether_any_error_was_found(tmp_path: Path) -> None:
    warned: Path = _file(tmp_path, "fifths.note", _FIFTHS)
    broken: Path = _file(tmp_path, "range.note", _OUT_OF_RANGE)
    assert check_piece_cli.main(argv=["--metre", "3/8", str(warned)]) == 0, "warnings never set it"
    assert check_piece_cli.main(argv=["--metre", "4/4", str(broken)]) == 1, "two errors, status 1"
    assert check_piece_cli.main(argv=["--metre", "4/4", str(warned), str(broken)]) == 1


def _cli_check(notes: list[Note]) -> list[PieceFault]:
    """`check_piece` with the CLI's own arguments (`main`): the argument set A of design S4.6."""
    return piece_checker.check_piece(
        notes=notes, metre=(3, 8), voice_ranges=default_voice_ranges(notes), pairs=PAIR_DEFAULT)


def check_the_reread_note_and_lines_check_as_the_in_memory_piece(tmp_path: Path) -> None:
    """PARITY: RH top-line dyads (grip tones below the line) and LH grips (above the bass), written and re-read."""
    notes: list[Note] = gripping_piece()
    reread: list[Note] = check_piece_cli.load_note_csv(path=write_piece(notes, tmp_path))
    in_memory: list[PieceFault] = _cli_check(notes)
    assert any(f.kind == "parallel_perfect" for f in in_memory), in_memory      # the lines' twelfths are seen
    assert _cli_check(reread) == in_memory


def check_without_its_lines_the_same_note_reads_another_line(tmp_path: Path) -> None:
    """MUST-REJECT twin: drop the sidecar and the RH line falls to the grip tones, so the faults differ."""
    notes: list[Note] = gripping_piece()
    note: Path = write_piece(notes, tmp_path)
    note.with_suffix(".lines").unlink()
    bare: list[Note] = check_piece_cli.load_note_csv(path=note)
    assert [n.pitch for n in voice_lines(notes=bare)[0]] != [n.pitch for n in voice_lines(notes=notes)[0]]
    assert _cli_check(bare) != _cli_check(notes)
