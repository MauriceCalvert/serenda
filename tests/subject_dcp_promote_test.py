"""Tests for DCP subject promotion (certified manifest -> committed library).

Promotion is a VERBATIM copy into the tracked store: the search already ranks
and caps its survivors. The tests cover the committed on-disk shape (manifest
copied intact + provenance), manifest discovery over both layouts, and the
falsifiable reject of a frame-less manifest.
"""
import json
from pathlib import Path

import pytest
import yaml

from subject_generator.subject_dcp_promote import (
    discover_manifests, promote_manifest,
)

_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"}


def _row(*, seed: int, home_key: str) -> dict:
    """A minimal renderable survivor row (the fields DcpSubjectSource needs)."""
    return {
        "seed": seed, "home_key": home_key,
        "subject_degrees": [1, 4, 2, 3, 5], "subject_durations": ["1/4"] * 5,
        "subject_pitch_levels": [0, 3, 1, 2, -3],
        "cs_degrees": [6, 7, 6, 5, 4], "cs_durations": ["1/4"] * 5,
        "cs_pitch_levels": [0, 1, 0, -1, -2], "kopfmotiv_notes": 3,
    }


def check_promote_copies_manifest_verbatim_with_provenance(tmp_path: Path) -> None:
    """The certified manifest is copied intact to dest/<frame>/ (every subject
    kept, no curation) beside a provenance stamp; the frame dir encodes the metre
    and bar-length."""
    src: Path = tmp_path / "dcp_search_results.yaml"
    manifest: dict = {
        "frame": _FRAME, "pairs_collected": 42,
        "subjects": [_row(seed=0, home_key="C"), _row(seed=1, home_key="Cm"),
                     _row(seed=2, home_key="C")],
    }
    src.write_text(yaml.safe_dump(manifest), encoding="utf-8")
    dest_root: Path = tmp_path / "committed"

    frame_dir: str = promote_manifest(
        src=src, dest_root=dest_root, git_rev="deadbeef")

    assert frame_dir == "4-4_1bar_bar"
    committed: dict = yaml.safe_load(
        (dest_root / frame_dir / "dcp_search_results.yaml").read_text("utf-8"))
    assert committed["frame"] == _FRAME
    assert len(committed["subjects"]) == 3  # every subject, verbatim
    prov: dict = json.loads(
        (dest_root / frame_dir / "provenance.json").read_text("utf-8"))
    assert prov["git_rev"] == "deadbeef"
    assert prov["subjects"] == 3
    assert prov["minor"] == 1  # the one Cm row
    assert prov["sweep_counts"]["pairs_collected"] == 42


def check_promote_rejects_frameless_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a manifest with no frame header is refused, not guessed."""
    src: Path = tmp_path / "dcp_search_results.yaml"
    src.write_text(yaml.safe_dump(
        {"subjects": [_row(seed=0, home_key="C")]}), encoding="utf-8")
    with pytest.raises(AssertionError, match="frame header"):
        promote_manifest(src=src, dest_root=tmp_path / "d", git_rev="x")


def check_promote_rejects_empty_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a framed manifest listing no subjects is refused."""
    src: Path = tmp_path / "dcp_search_results.yaml"
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subjects": []}), "utf-8")
    with pytest.raises(AssertionError, match="no subjects"):
        promote_manifest(src=src, dest_root=tmp_path / "d", git_rev="x")


def check_discover_flat_and_tree(tmp_path: Path) -> None:
    """Discovery finds a single root manifest and a campaign tree."""
    flat: Path = tmp_path / "flat"
    flat.mkdir()
    (flat / "dcp_search_results.yaml").write_text("frame: {}", encoding="utf-8")
    assert discover_manifests(flat) == [flat / "dcp_search_results.yaml"]

    tree: Path = tmp_path / "tree"
    for sub in ("4-4_2bar_bar", "4-4_1bar_beat"):
        (tree / sub).mkdir(parents=True)
        (tree / sub / "dcp_search_results.yaml").write_text("f", encoding="utf-8")
    found: list[Path] = discover_manifests(tree)
    assert len(found) == 2 and all(p.name == "dcp_search_results.yaml" for p in found)
