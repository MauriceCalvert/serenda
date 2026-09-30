"""The library draw's consort gates (`subject_source_dcp_select._consort_pool`, docs/Tier3_Design/nvoice_parts.md
S10.6 item 158) run exactly when the brief's consort binds a single-line player (`FormationBinding.single_line_stems`):
ON for a one-body pair of single-line players (harp -- a body or `pair_class` test would switch it off) and for a solo
beside a keyboard's hands (the hands contribute the keyboard's stem), OFF for a keyboard consort (a `consort is not
None` test would switch it on) and with no consort.

RUNS ALONE: it monkeypatches the module's `consort_admits` -- a refusing stand-in proves the gate ran (its refusal
names the consort's stems) or did not (the pool comes back whole); a recording one shows what the gate asked. The
frame is a two-line one, below the weave's line count, so the register-arch gate never runs (it is not under test).
The brief's `instrumentation` is set as the resolver fills it while the field lives (K12b deletes it). The consorts
named are data (M010 binds `src/`); every expected stem is read from the consort file, never copied from it.
"""
from __future__ import annotations

import dataclasses
import re
from pathlib import Path

import pytest
import yaml

import subject_source_dcp_select
from common.constants import CONSORTS_DIR, WEAVE_LINE_COUNT
from common.domain import ResolvedBrief
from common.testing.dto_builders import a_brief
from mix.consort import consort_voice_count
from subject_source_dcp_select import _consort_pool

_POOL: list[dict] = [{"stem": "row_a"}, {"stem": "row_b"}]
_FRAME_DIR: str = "4-4_1bar_bar"
_MANIFEST: Path = Path(_FRAME_DIR) / "subject_prizes.yaml"
# A two-line frame: below the weave's line count, so the arch gate returns the playable pool untouched.
_TWO_LINE_FRAME: dict = {"voice_count": WEAVE_LINE_COUNT - 1}
_ONE_BODY_SINGLE_LINE: str = "harp"
_KEYBOARD_CONSORT: str = "harpsichord"
_SOLO_BESIDE_HANDS: str = "flute_harpsichord"


def _row_stems(consort: str) -> tuple[str, ...]:
    """Each row's `instrument:`, in row order, read straight from `data/consorts/<consort>.yaml`."""
    doc: dict = yaml.safe_load((CONSORTS_DIR / f"{consort}.yaml").read_text(encoding="utf-8"))
    return tuple(str(v["instrument"]) for v in doc["voices"])


def _brief(*, consort: str | None, voice_count: int, instrumentation: tuple[str, ...] | None) -> ResolvedBrief:
    return dataclasses.replace(a_brief(voice_count=voice_count), consort=consort, instrumentation=instrumentation)


def _pool(brief: ResolvedBrief) -> list[dict]:
    return _consort_pool(pool=list(_POOL), brief=brief, frame=_TWO_LINE_FRAME, frame_dir=_FRAME_DIR,
                         manifest_path=_MANIFEST)


def _refuse_every_row(*, row: dict, instruments: tuple[str, ...], mode: str) -> list[str]:
    """A `consort_admits` stand-in that finds every row unplayable."""
    return [f"stand-in: {row['stem']} refused for {list(instruments)} in {mode}"]


def check_a_one_body_single_line_consort_runs_the_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: harp seats two single-line parts on ONE body; the gate runs and, every row refused, names its stems."""
    monkeypatch.setattr(subject_source_dcp_select, "consort_admits", _refuse_every_row)
    stems: tuple[str, ...] = _row_stems(_ONE_BODY_SINGLE_LINE)
    brief: ResolvedBrief = _brief(consort=_ONE_BODY_SINGLE_LINE,
                                  voice_count=consort_voice_count(_ONE_BODY_SINGLE_LINE), instrumentation=stems)
    with pytest.raises(AssertionError, match=re.escape(f"is playable by consort {list(stems)}")):
        _pool(brief)


def check_a_keyboard_consort_leaves_the_pool_untouched(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subject_source_dcp_select, "consort_admits", _refuse_every_row)
    brief: ResolvedBrief = _brief(consort=_KEYBOARD_CONSORT, voice_count=consort_voice_count(_KEYBOARD_CONSORT),
                                  instrumentation=None)
    assert _pool(brief) == _POOL


def check_no_consort_leaves_the_pool_untouched(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subject_source_dcp_select, "consort_admits", _refuse_every_row)
    assert _pool(a_brief()) == _POOL, "fixture: a_brief names no consort"


def check_a_solo_beside_a_keyboards_hands_asks_with_every_stem(monkeypatch: pytest.MonkeyPatch) -> None:
    """The flute beside the harpsichord's two held hands: the gate asks about every row with all three stems, the
    keyboard's once per hand."""
    asked: list[tuple[str, ...]] = []

    def _admit_and_record(*, row: dict, instruments: tuple[str, ...], mode: str) -> list[str]:
        asked.append(instruments)
        return []

    monkeypatch.setattr(subject_source_dcp_select, "consort_admits", _admit_and_record)
    stems: tuple[str, ...] = _row_stems(_SOLO_BESIDE_HANDS)
    brief: ResolvedBrief = _brief(consort=_SOLO_BESIDE_HANDS, voice_count=consort_voice_count(_SOLO_BESIDE_HANDS),
                                  instrumentation=stems)
    assert _pool(brief) == _POOL
    assert asked == [stems] * len(_POOL), asked
