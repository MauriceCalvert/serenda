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
from analysis.workflow_args import FORM, OPENING, TIER2, args_path, payload_path

# The projected feat, pinned by `==` so a field added or dropped is loud rather than
# additive-silent. `key_auth`/`mode` joined it at #0255 (the anchor in form.js/opening.js
# tests key_auth and this projection never carried it, so the anchor was dead in every
# committed run); `treb`/`bass`/`bassstep`/`bassleap`/`unnamed` replaced the `rh_`/`lh_`
# names at #0256; `tempo` left because the canonical corpus drops it entire (E13) and a
# projected 0 is a number an agent would compare against.
# The CATALOGUE address (`cat`/`num`/`ord`/`title`/`genre`/`work_genre`) is merged in
# beside the projection: a movement id does not survive a rebuild, so a payload keyed only
# on it cannot express the prelude-to-fugue relation.
_FEAT_KEYS = {"n", "key", "mode", "key_auth", "metre", "homo", "curr", "run", "axis",
              "ped", "bassstep", "bassleap", "imit", "treb", "bass", "unnamed",
              "cat", "num", "ord", "title", "genre", "work_genre"}
# WTC I no. 1: prelude + fugue, addressed by catalogue so it survives a rebuild.
_SLICE = Slice(name="bwv846", catalog="BWV", numbers=(846,))


def check_prepare_over_a_canonical_slice(canonical_db, tmp_path) -> None:
    payload = prepare(_SLICE, canonical_db, str(tmp_path))
    assert len(payload["feats"]) == 2
    assert len(payload["nums"]) == 2
    assert set(payload["feats"][0]) == _FEAT_KEYS          # projected to the workflow shape
    assert payload["db"] == "canonical.db"
    # The three `{id -> absolute path}` maps and `repo_root` are GONE (#0276): a workflow
    # is launched with the slice's ADDRESS and derives them. `sample` is the spanning
    # subset of the roster the PICK phase reads (whole roster where no cap is set). `prepare`
    # writes args.json itself and reads it straight back, so reaching here means the folder
    # validated -- the set is `workflow_args.ARGS_KEYS`, pinned literally so a contract change
    # is loud rather than additive-silent.
    assert set(payload) == {"workset", "label", "db", "nums", "sample", "feats"}
    assert os.path.isfile(args_path(str(tmp_path)))
    for num in payload["nums"]:
        for kind in (OPENING, FORM, TIER2):
            assert os.path.isfile(payload_path(str(tmp_path), kind, num)), (kind, num)


def check_the_payload_carries_the_catalogue_address(canonical_db, tmp_path) -> None:
    """REJECT fixture for the id-only payload (#0226, plan stage 4). A movement id is
    assigned by the build and a rebuild reassigns it, so `(catalog, number, ordinal)` is
    the only address a workflow can use to say "this prelude and THAT fugue"."""
    feats = prepare(_SLICE, canonical_db, str(tmp_path))["feats"]
    addressed = {(f["cat"], f["num"], f["ord"]) for f in feats}
    assert addressed == {("BWV", "846", 1), ("BWV", "846", 2)}, addressed


def check_the_key_is_read_from_the_corpus_not_withheld(canonical_db, tmp_path) -> None:
    """REJECT fixture for #0255, direction A. BWV 846 is C major with CATALOGUE authority;
    HEAD read `?` for all 1,230 prepared movements and carried key_auth on none."""
    feats = prepare(_SLICE, canonical_db, str(tmp_path))["feats"]
    assert all(f["key"] == "C" and f["mode"] == "major" for f in feats), feats
    assert all(f["key_auth"] == "catalogue" for f in feats), feats


def check_the_tier2_report_states_its_method_and_confidence(canonical_db, tmp_path) -> None:
    """#0258: the layers are read, and NOTHING is printed without the method and
    confidence beside it -- a report that dropped them would launder a heuristic into a
    fact, which is #0257's defect one layer down."""
    payload = prepare(_SLICE, canonical_db, str(tmp_path))
    text = open(payload_path(str(tmp_path), TIER2, payload["nums"][0]),
                encoding="utf-8").read()
    for section in ("KEY AREAS", "CADENCES", "SECTIONS", "CLASS", "THEMES", "HARMONY"):
        assert section in text, section
    assert "authored-heuristic" in text, "the class layer must name its method"
    assert "TEMPLATE" in text, "the section template warning must survive"


def check_prepare_writes_digests(canonical_db, tmp_path) -> None:
    payload = prepare(_SLICE, canonical_db, str(tmp_path))
    num = payload["nums"][0]
    opening = payload_path(str(tmp_path), OPENING, num)
    assert os.path.isfile(opening)
    text = open(opening, encoding="utf-8").read()
    assert text.startswith("## sourceFile") and "offset,midi,duration" in text
    digest = open(payload_path(str(tmp_path), FORM, num), encoding="utf-8").read()
    assert "TONAL PATH" in digest
    # REJECT fixtures for the two deleted markers (#0257, #0259). Grep-level, because the
    # defect was what the digest ASSERTED to the agent, which no numeric test can reach.
    assert "CADENCE / ARREST" not in digest
    assert "~b" not in digest
    assert "inferred key is NOISE" not in digest
