"""The texture preset's hand-off key (planner/texture_preset_handoffs.py; docs/Tier3_Design/figure_memory.md S5): the
shipped presets' palettes, the parser's accept, and ONE must-reject fixture per rule S5 names -- each a valid block
with one rule broken, matched on its refusal (E007). The key's presence (a missing, extra or repeated top key) is the
loader's exact-key gate, refused in texture_preset_load_test.
"""
import re
from collections.abc import Callable

import pytest

from common.domain_texture_preset import HandoffPolicy
from planner.texture_preset_handoffs import handoffs
from planner.texture_preset_load import load_texture_preset

_SRC = "probe"


@pytest.mark.parametrize("name", ["arch_2v", "runner_companions_2v", "leaping_bass_2v"])
def check_every_shipped_spun_preset_reports_echo(name: str) -> None:
    """S5's N=2 policy: every spun palette is echo alone, reported over the preset's own formations."""
    policy: HandoffPolicy = load_texture_preset(name=name).handoffs
    assert (policy.palette, policy.mode) == (("echo",), "report") and policy.formations and policy.provenance


def _handoffs() -> dict:
    return {"palette": ["echo"], "marks": {"mode": "report", "formations": ["keyboard_2", "duo_2"],
                                           "provenance": "N=2 marks are report"}}


def check_a_report_parses_to_its_policy() -> None:
    assert handoffs(raw=_handoffs(), voice_count=2, source=_SRC) == HandoffPolicy(
        palette=("echo",), mode="report", formations=("keyboard_2", "duo_2"), provenance="N=2 marks are report")


def _handoff(*, voice_count: int = 2, **changes: object) -> Callable[[], object]:
    raw: dict = _handoffs()
    for key, value in changes.items():
        if key in raw:
            raw[key] = value
            continue
        raw["marks"][key] = value
    return lambda: handoffs(raw=raw, voice_count=voice_count, source=_SRC)


_PALETTE = "palette must list distinct marks of ['echo', 'entry', 'yield']"
_FORMATIONS = "must be distinct formations of"
_REJECTS: list[tuple[str, Callable[[], object], str]] = [
    # The block's keys.
    ("a handoffs key missing", lambda: handoffs(raw={"palette": ["echo"]}, voice_count=2, source=_SRC),
     "keys ['palette'] != required ['marks', 'palette']"),
    ("a handoffs key extra", lambda: handoffs(raw={**_handoffs(), "draw": "census"}, voice_count=2, source=_SRC),
     "keys ['draw', 'marks', 'palette'] != required ['marks', 'palette']"),
    ("a marks key missing", lambda: handoffs(raw={"palette": ["echo"], "marks": {"mode": "report", "formations": [
        "keyboard_2"]}}, voice_count=2, source=_SRC),
     "marks: keys ['formations', 'mode'] != required ['formations', 'mode', 'provenance']"),
    # The palette.
    ("an unknown mark", _handoff(palette=["echo", "cross"]), _PALETTE),
    ("an empty palette", _handoff(palette=[]), _PALETTE),
    ("a repeated mark", _handoff(palette=["echo", "echo"]), _PALETTE),
    # The policy and its realisability.
    ("a marks mode other than report at N=2", _handoff(mode="hard"), "marks mode 'hard' must be 'report' at N=2"),
    ("an unknown marks mode", _handoff(voice_count=3, mode="forced"), "marks mode 'forced' must be 'report'"),
    ("echo under hard", _handoff(voice_count=3, mode="hard"), "`echo` is REPORTABLE ONLY"),
    ("entry in a spun palette", _handoff(palette=["echo", "entry"]),
     "`entry` is refused on a spun preset until T1's PresenceRest"),
    ("yield in a spun palette", _handoff(palette=["yield"]), "`yield` is refused until a texture plan guarantees"),
    ("a report without provenance", _handoff(provenance="  "), "a report policy names its provenance, got '  '"),
    ("a report whose provenance is no text", _handoff(provenance=None), "a report policy names its provenance"),
    # The formations a report covers.
    ("a report bound to a formation outside the pre-core genres' set", _handoff(formations=["keyboard_2", "keyboard_3"]),
     f"formations ['keyboard_2', 'keyboard_3'] {_FORMATIONS}"),
    ("a report bound to no formation", _handoff(formations=[]), f"formations [] {_FORMATIONS}"),
    ("a formation named twice", _handoff(formations=["duo_2", "duo_2"]), _FORMATIONS),
]


@pytest.mark.parametrize("build, message", [(b, m) for _, b, m in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_the_handoffs_key_rejects(build: Callable[[], object], message: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(message)):
        build()
