"""`tools/bob_sheet.py`: the multi-part blind read assembled from a composed piece's `.formation` sidecar
(workflow/runbook.md S5; docs/Tier3_Design/nvoice_parts.md S8.3).

Every fixture is built in `tmp_path`, never read from `output/`; each sidecar is written by the driver's own writer
(`driver_outputs._write_formation`) from a real binding, so the reader is tested against what compose writes.
Must-reject first (E007): no sidecar, a one-part piece, a name carrying the stem, a name with a separator or a dot,
and an existing file. Then a two-part and a three-part piece assemble.
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bob_sheet as tool  # noqa: E402

from common.domain_formation_binding import FormationBinding  # noqa: E402
from common.formation_binding import load_default_binding  # noqa: E402
from driver_outputs import _write_formation  # noqa: E402
from mix.consort import consort_placeholders, load_consort_binding  # noqa: E402

_STEM: str = "fixture_C_1000"    # the <genre>_<key>_<seed> shape; no roster genre (M010)
# A composed .note's bytes, a CRLF among them, so the copy is proved byte for byte and not re-encoded.
_NOTE: bytes = b"offset,midi,duration,track,bar,beat,pitch\r\n0,60,1/4,0,1,1,C4\n0,48,1/4,1,1,1,C3\n"


def _piece(folder: Path, *, binding: FormationBinding | None, placeholders: frozenset[int] = frozenset()) -> Path:
    """A composed piece in *folder*: its `.note` and, unless *binding* is None, the sidecar the driver writes."""
    folder.mkdir(parents=True, exist_ok=True)
    note = folder / f"{_STEM}.note"
    note.write_bytes(_NOTE)
    if binding is not None:
        _write_formation(output_dir=folder, trace_name=_STEM, binding=binding, placeholders=placeholders)
    return note


def _two_part(folder: Path) -> Path:
    return _piece(folder, binding=load_default_binding(voice_count=2))


def _three_part(folder: Path) -> Path:
    return _piece(folder, binding=load_consort_binding("wind_trio", voice_count=3),
                  placeholders=consort_placeholders("wind_trio"))


def check_a_piece_without_its_sidecar_is_refused(tmp_path: Path) -> None:
    note = _piece(tmp_path / "piece", binding=None)
    with pytest.raises(AssertionError, match="compose the piece again"):
        tool.assemble(note=note, out_dir=tmp_path / "out")
    assert not (tmp_path / "out").exists()


def check_a_one_part_piece_is_refused(tmp_path: Path) -> None:
    note = _piece(tmp_path / "piece", binding=load_consort_binding("cello_solo", voice_count=1))
    assert tool.formation_line_of(note) == "formation: track 0 cello"
    with pytest.raises(AssertionError, match="names ONE part"):
        tool.assemble(note=note, out_dir=tmp_path / "out")


@pytest.mark.parametrize("name", [_STEM, f"{_STEM}_copy", f"x_{_STEM.upper()}"])
def check_a_name_carrying_the_stem_is_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(AssertionError, match="carries the piece's stem"):
        tool.assemble(note=_two_part(tmp_path / "piece"), out_dir=tmp_path / "out", name=name)


@pytest.mark.parametrize("name", ["a/b", "a\\b", "piece.A", ".", "..", "../piece_A", ""])
def check_a_name_that_is_not_one_plain_component_is_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(AssertionError, match="neutral name"):
        tool.assemble(note=_two_part(tmp_path / "piece"), out_dir=tmp_path / "out", name=name)


@pytest.mark.parametrize("existing", ["piece_A.note", "piece_A.prompt.txt"])
def check_an_existing_file_is_never_overwritten(tmp_path: Path, existing: str) -> None:
    out = tmp_path / "out"
    out.mkdir()
    (out / existing).write_text("already here", encoding="utf-8")
    with pytest.raises(AssertionError, match="never overwrites"):
        tool.assemble(note=_two_part(tmp_path / "piece"), out_dir=out)
    assert (out / existing).read_text(encoding="utf-8") == "already here"


@pytest.mark.parametrize("make", [_two_part, _three_part], ids=["two_part", "three_part"])
def check_a_multi_part_piece_assembles(tmp_path: Path, make: Callable[[Path], Path]) -> None:
    note = make(tmp_path / "piece")
    line = tool.formation_line_of(note)
    out = tmp_path / "out"
    prompt = tool.assemble(note=note, out_dir=out)
    copy = out / f"{tool.DEFAULT_NAME}.note"
    assert copy.read_bytes() == note.read_bytes() == _NOTE
    assert (out / f"{tool.DEFAULT_NAME}.prompt.txt").read_text(encoding="utf-8") == prompt + "\n"
    assert f"Its score information: `{line}`. Read EVERY note" in prompt, prompt
    assert f"read ONE piece, `{copy.resolve().as_posix()}` (CSV offset," in prompt, prompt
    assert f"Read `{tool.REPO.as_posix()}/workflow/bob.md` first." in prompt, prompt
    assert prompt.startswith("You are BOB. ") and prompt.endswith("faults most serious first, each with its 1-based bars.")
    assert _STEM not in prompt and not any(key in prompt for key in ("<repo>", "<path>", "piece_X")), prompt


def check_the_three_part_line_names_three_players(tmp_path: Path) -> None:
    line = tool.formation_line_of(_three_part(tmp_path))
    assert not tool.is_one_part(line) and line.count("(player ") == 3, line


def check_the_prompt_points_at_the_real_rubric() -> None:
    assert (tool.REPO / "workflow" / "bob.md").is_file()


def check_a_named_copy_takes_the_name(tmp_path: Path) -> None:
    prompt = tool.assemble(note=_two_part(tmp_path / "piece"), out_dir=tmp_path / "out", name="piece_B")
    assert (tmp_path / "out" / "piece_B.note").read_bytes() == _NOTE
    assert "/piece_B.note` (CSV" in prompt, prompt


def check_the_cli_prints_the_prompt(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    note = _two_part(tmp_path / "piece")
    assert tool.main([str(note), str(tmp_path / "out"), "--name", "piece_C"]) == 0
    printed = capsys.readouterr().out
    assert printed == (tmp_path / "out" / "piece_C.prompt.txt").read_text(encoding="utf-8"), printed
