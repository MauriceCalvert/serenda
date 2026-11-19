"""The optional CLI override preserves a brief's preset unless explicit."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose import _build_parser
from compose_brief_args import brief_dict_from_args


def check_ornament_flag_uses_the_same_brief_key_for_inline_and_yaml(tmp_path: Path) -> None:
    parser = _build_parser()
    brief = tmp_path / "brief.yaml"
    brief.write_text("genre: prelude\nornamentation: ornate\n", encoding="utf-8")
    assert "ornamentation" not in brief_dict_from_args(parser.parse_args(["--genre", "prelude"]))
    assert brief_dict_from_args(parser.parse_args([str(brief)]))["ornamentation"] == "ornate"
    for preset in ("plain", "moderate", "ornate"):
        inline = parser.parse_args(["--genre", "prelude", "--ornament", preset])
        override = parser.parse_args([str(brief), "--ornament", preset])
        assert brief_dict_from_args(inline)["ornamentation"] == preset
        assert brief_dict_from_args(override)["ornamentation"] == preset
    with pytest.raises(SystemExit):
        parser.parse_args(["--genre", "prelude", "--ornament", "dense"])
