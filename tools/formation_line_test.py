"""The FORMATION line (docs/Tier3_Design/nvoice_parts.md S8.3): every literal line of the design, read from a DATA
fixture (`formation_line_cases.yaml`, never by scraping a document), and the tool run on every shipped consort.

Must-reject first (E007): a line built on a changed seating differs from the fixture's.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import print_formation_line as tool  # noqa: E402

from annotation.formation_line import SEPARATOR, formation_line  # noqa: E402
from common.constants import CONSORTS_DIR  # noqa: E402
from common.constants_formation import PART_BAND_BODY, PART_FUNCTION_FOUNDATION, PART_FUNCTION_LINE, STAVES_ONE  # noqa: E402
from common.domain_formation import (  # noqa: E402
    BodySpec, Formation, HomeSource, PartSpec, PresenceSpec,
)
from common.domain_formation_binding import FormationBinding, PartBinding  # noqa: E402
from mix.consort import consort_voice_count  # noqa: E402

_CASES: dict = yaml.safe_load((Path(__file__).resolve().parent / "formation_line_cases.yaml").read_text(encoding="utf-8"))
_DEFAULT: str = "<default>"


def _binding(case: dict) -> FormationBinding:
    names = [name for name, _ in case["parts"]]
    parts = tuple(
        PartSpec(name=name, body=body, band=PART_BAND_BODY, label=name,
                 function=PART_FUNCTION_FOUNDATION if i == len(names) - 1 else PART_FUNCTION_LINE,
                 home=HomeSource(kind="band_centre", half_width=5))
        for i, (name, body) in enumerate(case["parts"]))
    body_names = list(dict.fromkeys(body for _, body in case["parts"]))
    bodies = tuple(BodySpec(name=b, order=tuple(n for n, pb in case["parts"] if pb == b), hand_span=None,
                            staves=STAVES_ONE, staff_of=()) for b in body_names)
    formation = Formation(name=case["name"], parts=parts, bodies=bodies, home_groups=(), eligible=tuple(names),
                          presence=PresenceSpec(tacet_causes=(), silent_bar_share=None), fusion_max_bars=1,
                          collision_max_beats=1)
    return FormationBinding(formation=formation, rows=tuple(
        PartBinding(part=name, instrument=stem, actuators=tuple(acts))
        for name, (stem, acts) in zip(names, case["rows"])))


def _line(case: dict) -> str:
    return formation_line(binding=_binding(case), labels=case["labels"], actuator_counts=case["actuators"],
                          placeholders=frozenset(case["placeholders"]))


def check_a_changed_seating_prints_a_different_line() -> None:
    case = next(c for c in _CASES["cases"] if c["name"] == "keyboard_2")
    swapped = {**case, "rows": [case["rows"][1], case["rows"][0]]}
    assert _line(swapped) != case["line"]


@pytest.mark.parametrize("case", _CASES["cases"], ids=lambda c: c["name"])
def check_every_literal_line_of_the_design(case: dict) -> None:
    assert _line(case) == case["line"]


def check_the_groups_are_joined_by_a_spaced_middle_dot() -> None:
    assert SEPARATOR == " " + chr(0x00B7) + " "


@pytest.mark.parametrize("consort", [_DEFAULT] + sorted(p.stem for p in CONSORTS_DIR.glob("*.yaml")))
def check_every_shipped_consort_prints_its_line(consort: str) -> None:
    line = (tool.line_for(consort=None, voice_count=2) if consort == _DEFAULT
            else tool.line_for(consort=consort, voice_count=consort_voice_count(consort)))
    assert line.startswith("formation: track")
    expected = _CASES["shipped"].get(consort)
    assert expected is None or line == expected, (consort, line)


def check_the_organ_trio_reads_its_line_off_its_own_instrument_file() -> None:
    """Stage O: the shipped organ_trio formation on organ_two_manual's three actuators prints the design's line from
    the instrument file's own label and actuator count (no consort binds it until O.1)."""
    from annotation.formation_line import formation_line_of_binding
    from common.formation_load import load_formation
    formation = load_formation("organ_trio")
    binding = FormationBinding(formation=formation, rows=tuple(
        PartBinding(part=p.name, instrument="organ_two_manual", actuators=(p.name,)) for p in formation.parts))
    expected = next(c["line"] for c in _CASES["cases"] if c["name"] == "organ_trio")
    assert formation_line_of_binding(binding=binding, placeholders=frozenset()) == expected


def check_the_tool_reads_a_brief(tmp_path: Path) -> None:
    brief = tmp_path / "x.brief"
    brief.write_text("genre: sinfonia\nvoice_count: 3\nconsort: wind_trio\n", encoding="utf-8")
    assert tool.line_of_brief(brief) == _CASES["shipped"]["wind_trio"]
    brief.write_text("genre: invention\nvoice_count: 2\n", encoding="utf-8")
    assert tool.line_of_brief(brief) == _CASES["shipped"][_DEFAULT]
