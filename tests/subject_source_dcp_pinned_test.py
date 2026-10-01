"""The committed frame's PIN-ONLY store (subject_source_dcp_pinned): a pin may name a row a re-sweep dropped, no
seed draw ever sees one, and a malformed or ambiguous store is refused naming the fix.

Built 2026-10-01 after the subject-quality re-sweep orphaned the pins of published 010 (`prize_Am_1283_160`) and
the approved duetto D/37 (`prize_C_42_09`). Every must-reject below fails without its assert.
"""
import dataclasses
from pathlib import Path

import pytest
import yaml

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_frame import PINNED_MANIFEST
from subject_source_dcp import DcpSubjectSource
from tests.subject_source_dcp_test import _FRAME, _MAJ_A, _MAJ_B, _MIN_C, _library

_FRAME_DIR: str = "4-4_1bar_bar_2v"
_KEPT: dict = dict(_MAJ_B, stem="prize_C_42_09")


def _store(root: Path, entries: list[dict], frame: dict = _FRAME) -> None:
    """Write the frame's pin-only store beside the manifest _library wrote."""
    (root / _FRAME_DIR / PINNED_MANIFEST).write_text(
        yaml.safe_dump({"frame": frame, "pinned": entries}), encoding="utf-8")


def _entry(row: dict) -> dict:
    return {"pinned_by": "duetto D/37", "from_rev": "5234e80e6", "row": row}


def _brief(**kw):
    return a_brief(mode="major", home_key="C", metre=(4, 4), subject_length_bars=1, harmonic_rhythm="bar", **kw)


def check_a_pin_names_a_row_of_the_pin_only_store(tmp_path: Path) -> None:
    """A pin on a stem the manifest no longer lists resolves to the store's verbatim row (ignoring case), and the
    pair names it -- the published or approved piece composes on the subject it was composed on."""
    root: Path = _library(tmp_path, [_MAJ_A])
    _store(root, [_entry(_KEPT)])
    pinned: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=dataclasses.replace(_brief(seed=0), subject_stem="prize_c_42_09"))
    assert pinned.subject_degrees == _KEPT["subject_degrees"]
    assert pinned.source_stem == "prize_C_42_09"


def check_no_seed_draw_sees_the_pin_only_store(tmp_path: Path) -> None:
    """The store is PIN-ONLY: every seed draws the manifest's one major row, never the store's, so a blind
    draw is byte-identical with or without the store."""
    root: Path = _library(tmp_path, [_MAJ_A, _MIN_C])
    _store(root, [_entry(_KEPT)])
    source: DcpSubjectSource = DcpSubjectSource(library_root=root)
    drawn: set[str] = {source.generate(brief=_brief(seed=seed)).source_stem for seed in range(6)}
    assert drawn == {_MAJ_A["stem"]}


def check_a_stem_in_the_manifest_and_the_store_is_refused(tmp_path: Path) -> None:
    """REJECT: a stem both the manifest and the store name makes the pin ambiguous -- refused naming both."""
    root: Path = _library(tmp_path, [_MAJ_A, _KEPT])
    _store(root, [_entry(_KEPT)])
    with pytest.raises(AssertionError, match="in its manifest AND in its pin-only store"):
        DcpSubjectSource(library_root=root).generate(
            brief=dataclasses.replace(_brief(seed=0), subject_stem="prize_C_42_09"))


def check_a_store_of_another_frame_is_refused(tmp_path: Path) -> None:
    """REJECT: the store's rows render under the manifest's header, so a store stating another frame is
    refused naming both headers, never rendered under the wrong one."""
    root: Path = _library(tmp_path, [_MAJ_A])
    _store(root, [_entry(_KEPT)], frame={**_FRAME, "bars": 2})
    with pytest.raises(AssertionError, match="is not the manifest's"):
        DcpSubjectSource(library_root=root).generate(
            brief=dataclasses.replace(_brief(seed=0), subject_stem="prize_C_42_09"))


@pytest.mark.parametrize("entry, refusal", [
    ({"pinned_by": "", "from_rev": "x", "row": _KEPT}, "names no `pinned_by`"),
    ({"pinned_by": "010", "from_rev": "x", "row": dict(_KEPT, stem="")}, "carries a named `row:`"),
], ids=["no_reason", "unnamed_row"])
def check_a_malformed_store_entry_is_refused(tmp_path: Path, entry: dict, refusal: str) -> None:
    """REJECT: a row is kept only for a piece that pins it, and only a NAMED row can be pinned."""
    root: Path = _library(tmp_path, [_MAJ_A])
    _store(root, [entry])
    with pytest.raises(AssertionError, match=refusal):
        DcpSubjectSource(library_root=root).generate(brief=_brief(seed=0))
