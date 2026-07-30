"""Tests for the workflow-args driver (analysis_harness.md move C).

Repointed from the deleted `telemann_fantaisie` work-set to a canonical slice (S13), so
this now covers the reader dispatch and catalogue selection as well as the payload shape.
Keyed on counts and payload structure, never on movement ids: a corpus rebuild reassigns
them, which is what killed the id-pinned work-sets.
"""
from __future__ import annotations

import os

from analysis.io.selection import Slice
from analysis.run import prepare

_FEAT_KEYS = {"n", "key", "metre", "tempo", "homo", "curr", "run", "axis", "ped",
              "lhstep", "lhleap", "imit", "rho", "lho"}
# WTC I no. 1: prelude + fugue, addressed by catalogue so it survives a rebuild.
_SLICE = Slice(name="bwv846", catalog="BWV", numbers=(846,))


def check_prepare_over_a_canonical_slice(canonical_db, tmp_path) -> None:
    payload = prepare(_SLICE, canonical_db, str(tmp_path))
    assert len(payload["feats"]) == 2
    assert len(payload["nums"]) == 2
    assert set(payload["feats"][0]) == _FEAT_KEYS          # projected to the workflow shape
    assert payload["db"] == "canonical.db"
    assert len(payload["opening_notes"]) == 2 and len(payload["form_digests"]) == 2


def check_prepare_writes_digests(canonical_db, tmp_path) -> None:
    payload = prepare(_SLICE, canonical_db, str(tmp_path))
    key = sorted(payload["opening_notes"])[0]
    opening = payload["opening_notes"][key]
    assert os.path.isfile(opening)
    text = open(opening, encoding="utf-8").read()
    assert text.startswith("## sourceFile") and "offset,midi,duration" in text
    form = payload["form_digests"][key]
    assert "TONAL PATH" in open(form, encoding="utf-8").read()
