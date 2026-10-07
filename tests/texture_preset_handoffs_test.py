"""The texture preset's hand-off key (planner/texture_preset_handoffs.py; docs/Tier3_Design/figure_memory.md S5; a policy
PER MARK since KB3.3): the shipped presets' palettes, the parser's accepts, and ONE must-reject fixture per rule --
each a valid block with one rule broken, matched on its refusal (E007). The key's presence (a missing, extra or
repeated top key) is the loader's exact-key gate, refused in texture_preset_load_test.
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
    assert (policy.palette, policy.modes) == (("echo",), (("echo", "report"),)) and policy.formations
    assert policy.provenance and not policy.hard("echo")


def _handoffs() -> dict:
    return {"palette": ["echo"], "marks": {"modes": {"echo": "report"}, "formations": ["keyboard_2", "duo_2"],
                                           "provenance": "N=2 marks are report"}}


def _hard() -> dict:
    """KB3.3's shape (yield hard beside a reported echo, on keyboard_3): every rule refuses it now."""
    return {"palette": ["yield", "echo"], "marks": {"modes": {"yield": "hard", "echo": "report"},
                                                    "formations": ["keyboard_3"], "provenance": "his ruling (a)"}}


def check_a_report_parses_to_its_policy() -> None:
    assert handoffs(raw=_handoffs(), voice_count=2, source=_SRC) == HandoffPolicy(
        palette=("echo",), modes=(("echo", "report"),), formations=("keyboard_2", "duo_2"),
        provenance="N=2 marks are report")


def check_a_yield_is_refused_hard_or_reported() -> None:
    """Must-reject KB3.3's guaranteed yield (his ruling (a)): the texture that seated it went with KB3's dark code
    (deleted 2026-10-07), so `yield` is refused under either mode, never parsed into a policy no plan honours."""
    for mode in ("hard", "report"):
        raw = _hard()
        raw["marks"]["modes"]["yield"] = mode
        with pytest.raises(AssertionError, match="`yield` is refused on a spun preset"):
            handoffs(raw=raw, voice_count=3, source=_SRC)


def _handoff(*, voice_count: int = 2, base: Callable[[], dict] = _handoffs, **changes: object) -> Callable[[], object]:
    raw: dict = base()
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
    ("a marks key missing", lambda: handoffs(raw={"palette": ["echo"], "marks": {"modes": {"echo": "report"},
                                                                                "formations": ["keyboard_2"]}},
                                             voice_count=2, source=_SRC),
     "marks: keys ['formations', 'modes'] != required ['formations', 'modes', 'provenance']"),
    ("the old single mode", lambda: handoffs(raw={"palette": ["echo"], "marks": {"mode": "report", "formations": [
        "keyboard_2"], "provenance": "x"}}, voice_count=2, source=_SRC),
     "marks: keys ['formations', 'mode', 'provenance'] != required ['formations', 'modes', 'provenance']"),
    ("a mode for a mark outside the palette", _handoff(modes={"echo": "report", "yield": "hard"}),
     "marks modes: keys ['echo', 'yield'] != required ['echo']"),
    ("a palette mark with no mode", _handoff(palette=["echo", "yield"]),
     "marks modes: keys ['echo'] != required ['echo', 'yield']"),
    # The palette.
    ("an unknown mark", _handoff(palette=["echo", "cross"]), _PALETTE),
    ("an empty palette", _handoff(palette=[]), _PALETTE),
    ("a repeated mark", _handoff(palette=["echo", "echo"]), _PALETTE),
    # The policy and its realisability.
    ("a hard mark at N=2", _handoff(base=_hard), "mark 'yield' mode 'hard' must be 'report' at N=2"),
    ("an unknown mode", _handoff(voice_count=3, modes={"echo": "forced"}), "mark 'echo' mode 'forced' must be"),
    ("echo under hard", _handoff(voice_count=3, modes={"echo": "hard"}), "`echo` is REPORTABLE ONLY"),
    ("entry in a spun palette", _handoff(palette=["echo", "entry"], modes={"echo": "report", "entry": "report"}),
     "`entry` is refused on a spun preset until T1's PresenceRest"),
    ("yield merely reported", _handoff(voice_count=3, base=_hard, modes={"yield": "report", "echo": "report"}),
     "`yield` is refused on a spun preset"),
    ("a policy without provenance", _handoff(provenance="  "), "a policy names its provenance, got '  '"),
    ("a policy whose provenance is no text", _handoff(provenance=None), "a policy names its provenance"),
    # The formations a policy covers.
    ("a report bound to a new formation", _handoff(formations=["keyboard_2", "keyboard_3"]),
     f"formations ['keyboard_2', 'keyboard_3'] {_FORMATIONS}"),
    ("a report bound to no formation", _handoff(formations=[]), f"formations [] {_FORMATIONS}"),
    ("a formation named twice", _handoff(formations=["duo_2", "duo_2"]), _FORMATIONS),
]


@pytest.mark.parametrize("build, message", [(b, m) for _, b, m in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_the_handoffs_key_rejects(build: Callable[[], object], message: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(message)):
        build()
