"""Tests for the workflow-args driver (analysis_harness.md move C)."""
from __future__ import annotations

import os

from analysis.run import prepare

_FEAT_KEYS = {"n", "key", "metre", "tempo", "homo", "curr", "run", "axis", "ped",
              "lhstep", "lhleap", "imit", "rho", "lho"}


def check_prepare_telemann(telemann_db, tmp_path) -> None:
    payload = prepare("telemann_fantaisie", os.path.dirname(telemann_db), str(tmp_path))
    assert len(payload["feats"]) == 25
    assert set(payload["nums"]) == set(range(1, 14)) | set(range(25, 37))
    assert set(payload["feats"][0]) == _FEAT_KEYS          # projected to the workflow shape
    assert len(payload["opening_notes"]) == 25 and len(payload["form_digests"]) == 25


def check_prepare_writes_digests(telemann_db, tmp_path) -> None:
    payload = prepare("telemann_fantaisie", os.path.dirname(telemann_db), str(tmp_path))
    opening = payload["opening_notes"]["1"]
    assert os.path.isfile(opening)
    text = open(opening, encoding="utf-8").read()
    assert text.startswith("## sourceFile") and "offset,midi,duration" in text
    form = payload["form_digests"]["1"]
    assert "TONAL PATH" in open(form, encoding="utf-8").read()
