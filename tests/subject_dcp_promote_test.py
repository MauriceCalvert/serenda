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

from subject_generator.subject_dcp_frame import PINNED_MANIFEST, PRIZES_MANIFEST
from subject_generator.subject_dcp_promote import (
    discover_manifests, dropped_pins, promote_manifest,
)

_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"}


def _row(*, seed: int, home_mode: str) -> dict:
    """A minimal renderable, NAMED survivor row (the fields DcpSubjectSource needs)."""
    return {
        "stem": f"subject_{home_mode}_{seed}_{seed:02d}",
        "seed": seed, "home_mode": home_mode,
        "subject_degrees": [1, 4, 2, 3, 5], "subject_durations": ["1/4"] * 5,
        "subject_pitch_levels": [0, 3, 1, 2, -3],
        "cs_degrees": [6, 7, 6, 5, 4], "cs_durations": ["1/4"] * 5,
        "cs_pitch_levels": [0, 1, 0, -1, -2], "kopfmotiv_notes": 3,
    }


def check_promote_copies_manifest_verbatim_with_provenance(tmp_path: Path) -> None:
    """The certified manifest is copied intact to dest/<frame>/ (every subject
    kept, no curation) beside a provenance stamp; the frame dir encodes the metre
    and bar-length."""
    src: Path = tmp_path / "subject_prizes.yaml"
    manifest: dict = {
        "frame": _FRAME, "pairs_collected": 42,
        "subjects": [_row(seed=0, home_mode="major"), _row(seed=1, home_mode="minor"),
                     _row(seed=2, home_mode="major")],
    }
    src.write_text(yaml.safe_dump(manifest), encoding="utf-8")
    dest_root: Path = tmp_path / "committed"

    frame_dir: str = promote_manifest(
        src=src, dest_root=dest_root, git_rev="deadbeef")

    assert frame_dir == "4-4_1bar_bar_2v"
    committed: dict = yaml.safe_load(
        (dest_root / frame_dir / "subject_prizes.yaml").read_text("utf-8"))
    assert committed["frame"] == _FRAME
    assert len(committed["subjects"]) == 3  # every subject, verbatim
    prov: dict = json.loads(
        (dest_root / frame_dir / "provenance.json").read_text("utf-8"))
    assert prov["git_rev"] == "deadbeef"
    assert prov["subjects"] == 3
    assert prov["minor"] == 1  # the one Cm row
    assert prov["sweep_counts"]["pairs_collected"] == 42


def check_promote_mirrors_demos_and_clears_stale(tmp_path: Path) -> None:
    """The per-subject demo files travel with the manifest into dest/<frame>/; a prior
    promotion's demos there are cleared first (no orphans), a non-demo sibling is left
    behind, and the manifest/provenance are never mistaken for demos despite the shared
    .yaml suffix."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump(
        {"frame": _FRAME, "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    for name in ("prize_C_0_00.mid", "prize_C_0_00.note", "prize_C_0_00.pdf",
                 "prize_C_0_00.yaml"):
        (tmp_path / name).write_text("demo", encoding="utf-8")
    (tmp_path / "sweep.log").write_text("noise", encoding="utf-8")  # not a demo suffix
    dest_root: Path = tmp_path / "committed"
    frame_path: Path = dest_root / "4-4_1bar_bar_2v"
    frame_path.mkdir(parents=True)
    (frame_path / "prize_STALE.note").write_text("orphan", encoding="utf-8")

    promote_manifest(src=src, dest_root=dest_root, git_rev="x")

    present: set = {p.name for p in frame_path.iterdir()}
    assert {"prize_C_0_00.mid", "prize_C_0_00.note", "prize_C_0_00.pdf",
            "prize_C_0_00.yaml"} <= present    # every kind copied
    assert "prize_STALE.note" not in present   # stale demo cleared, no orphan
    assert "sweep.log" not in present          # non-demo suffix not copied
    assert {"subject_prizes.yaml", "provenance.json"} <= present  # not treated as demos


def check_promote_refuses_an_unfinalized_prize_span(tmp_path: Path) -> None:
    """FALSIFIABLE: a prize row with an empty stem is an un-finalized sweep; promotion
    refuses it (naming the finalizer) rather than committing a manifest whose prizes have
    no rendered demos. A subjects-only manifest (no prizes span) is unaffected."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({
        "frame": _FRAME,
        "prizes": [dict(_row(seed=0, home_mode="major"), stem=None)],
        "subjects": [_row(seed=0, home_mode="major")],
    }), encoding="utf-8")
    with pytest.raises(AssertionError, match="empty stem"):
        promote_manifest(src=src, dest_root=tmp_path / "committed", git_rev="x")


def check_promote_refuses_an_unnamed_subjects_row(tmp_path: Path) -> None:
    """FALSIFIABLE: every committed row is named (operator ruling 2026-09-15), so a subjects row
    with no stem is refused, naming the finalizer -- an unnamed subject could never be reported
    by a piece that played it, nor pinned."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({
        "frame": _FRAME,
        "subjects": [_row(seed=0, home_mode="major"),
                     dict(_row(seed=1, home_mode="major"), stem=None)],
    }), encoding="utf-8")
    with pytest.raises(AssertionError, match="with no stem"):
        promote_manifest(src=src, dest_root=tmp_path / "committed", git_rev="x")


def check_promote_records_which_composer_built_the_rows(tmp_path: Path) -> None:
    """provenance.json names the composer that built the rows: the manifest's `subject_source` stamp
    verbatim, and `product: unrecorded` for a manifest written before the stamp -- the absence is
    recorded, the product never guessed."""
    src: Path = tmp_path / "subject_prizes.yaml"
    stamp: dict = {"product": "complex", "archetype": "mixed", "rhythm_source": "inventions"}
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subject_source": stamp,
                                   "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    frame_dir: str = promote_manifest(src=src, dest_root=tmp_path / "stamped", git_rev="x")
    prov: dict = json.loads(
        (tmp_path / "stamped" / frame_dir / "provenance.json").read_text("utf-8"))
    assert prov["subject_source"] == stamp

    src.write_text(yaml.safe_dump(
        {"frame": _FRAME, "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    frame_dir = promote_manifest(src=src, dest_root=tmp_path / "legacy", git_rev="x")
    prov = json.loads((tmp_path / "legacy" / frame_dir / "provenance.json").read_text("utf-8"))
    assert prov["subject_source"] == {"product": "unrecorded"}


def check_promote_refuses_a_malformed_subject_source(tmp_path: Path) -> None:
    """FALSIFIABLE: a stamp naming no known product is refused, not copied into the provenance."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subject_source": {"product": "guessed"},
                                   "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    with pytest.raises(AssertionError, match="not one of"):
        promote_manifest(src=src, dest_root=tmp_path / "committed", git_rev="x")


def check_promote_refuses_a_sweep_of_the_retired_joint_product(tmp_path: Path) -> None:
    """FALSIFIABLE: the joint head-first product was retired after the ear preferred the complex frame
    (sg_engaging_subjects_solution.md 6, Session 4). A manifest a sweep of it wrote is refused BEFORE anything is
    written, so promoting it over a committed frame leaves that frame exactly as it was."""
    committed: Path = tmp_path / "committed"
    approved: Path = tmp_path / "complex" / PRIZES_MANIFEST
    approved.parent.mkdir()
    approved.write_text(yaml.safe_dump({"frame": _FRAME, "subject_source": {"product": "complex"},
                                        "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    frame_dir: str = promote_manifest(src=approved, dest_root=committed, git_rev="x")
    before: str = (committed / frame_dir / PRIZES_MANIFEST).read_text("utf-8")
    joint: Path = tmp_path / "joint" / PRIZES_MANIFEST
    joint.parent.mkdir()
    joint.write_text(yaml.safe_dump({"frame": _FRAME,
                                     "subject_source": {"product": "joint", "head_source": "enumerated"},
                                     "subjects": [_row(seed=1, home_mode="minor")]}), "utf-8")
    with pytest.raises(AssertionError, match="retired"):
        promote_manifest(src=joint, dest_root=committed, git_rev="x")
    assert (committed / frame_dir / PRIZES_MANIFEST).read_text("utf-8") == before, (
        "the refused joint manifest replaced the committed frame")


def check_promote_rejects_frameless_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a manifest with no frame header is refused, not guessed."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump(
        {"subjects": [_row(seed=0, home_mode="major")]}), encoding="utf-8")
    with pytest.raises(AssertionError, match="frame header"):
        promote_manifest(src=src, dest_root=tmp_path / "d", git_rev="x")


def check_promote_rejects_empty_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a framed manifest listing no subjects is refused."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subjects": []}), "utf-8")
    with pytest.raises(AssertionError, match="no subjects"):
        promote_manifest(src=src, dest_root=tmp_path / "d", git_rev="x")


def _frame_with_store(tmp_path: Path, kept: dict) -> Path:
    """A committed frame folder holding today's manifest (one row) and a pin-only store keeping *kept*."""
    frame_path: Path = tmp_path / "committed" / "4-4_1bar_bar_2v"
    frame_path.mkdir(parents=True)
    (frame_path / PRIZES_MANIFEST).write_text(yaml.safe_dump(
        {"frame": _FRAME, "subjects": [_row(seed=9, home_mode="major")]}), encoding="utf-8")
    (frame_path / PINNED_MANIFEST).write_text(yaml.safe_dump(
        {"frame": _FRAME, "pinned": [{"pinned_by": "010", "from_rev": "x", "row": kept}]}), encoding="utf-8")
    return frame_path


def check_promote_keeps_the_pin_only_store(tmp_path: Path) -> None:
    """A re-sweep's promote clears the prior demos (every other `.yaml` beside the manifest) but KEEPS the
    pin-only store byte for byte: it must outlive every re-sweep."""
    frame_path: Path = _frame_with_store(tmp_path, _row(seed=42, home_mode="major"))
    before: bytes = (frame_path / PINNED_MANIFEST).read_bytes()
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subjects": [_row(seed=0, home_mode="major")]}), "utf-8")
    promote_manifest(src=src, dest_root=tmp_path / "committed", git_rev="x")
    assert (frame_path / PINNED_MANIFEST).read_bytes() == before


def check_promote_refuses_a_manifest_reusing_a_pinned_stem(tmp_path: Path) -> None:
    """REJECT: a swept row named like a row the store keeps would make that pin ambiguous -- refused before
    anything is written, so the committed manifest stays as it was."""
    kept: dict = _row(seed=0, home_mode="major")
    frame_path: Path = _frame_with_store(tmp_path, kept)
    before: bytes = (frame_path / PRIZES_MANIFEST).read_bytes()
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({"frame": _FRAME, "subjects": [dict(_row(seed=1, home_mode="major"),
                                                                       stem=kept["stem"].upper())]}), "utf-8")
    with pytest.raises(AssertionError, match="keeps for a piece that pins it"):
        promote_manifest(src=src, dest_root=tmp_path / "committed", git_rev="x")
    assert (frame_path / PRIZES_MANIFEST).read_bytes() == before


def check_dropped_pins_names_a_published_pin_a_resweep_drops(tmp_path: Path) -> None:
    """REJECT (the promote CLI's gate): a pin today's manifest lists and the new manifest does not is DROPPED --
    unless the frame's store keeps it. A pin the frame never listed is not this frame's."""
    frame_path: Path = _frame_with_store(tmp_path, _row(seed=42, home_mode="major"))
    today: str = _row(seed=9, home_mode="major")["stem"]
    new: dict = {"frame": _FRAME, "subjects": [_row(seed=0, home_mode="major")]}
    pins: set[str] = {today.casefold(), "prize_c_42_42", "subject_major_42_42", "elsewhere"}
    assert dropped_pins(manifest=new, dest=frame_path, pins=pins) == [today.casefold()]
    assert dropped_pins(manifest={**new, "subjects": [_row(seed=9, home_mode="major")]},
                        dest=frame_path, pins=pins) == []
    # The procedure the refusal names: carry the row into the store first, and the re-sweep may drop it.
    carried: Path = _frame_with_store(tmp_path / "carried", _row(seed=9, home_mode="major"))
    assert dropped_pins(manifest=new, dest=carried, pins=pins) == []


def check_discover_flat_and_tree(tmp_path: Path) -> None:
    """Discovery finds a single root manifest and a campaign tree."""
    flat: Path = tmp_path / "flat"
    flat.mkdir()
    (flat / "subject_prizes.yaml").write_text("frame: {}", encoding="utf-8")
    assert discover_manifests(flat) == [flat / "subject_prizes.yaml"]

    tree: Path = tmp_path / "tree"
    for sub in ("4-4_2bar_half_bar_2v", "4-4_1bar_bar_2v"):
        (tree / sub).mkdir(parents=True)
        (tree / sub / "subject_prizes.yaml").write_text("f", encoding="utf-8")
    found: list[Path] = discover_manifests(tree)
    assert len(found) == 2 and all(p.name == "subject_prizes.yaml" for p in found)
