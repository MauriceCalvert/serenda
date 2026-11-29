"""Promote DCP search survivors into the committed subject library.

    .venv/Scripts/python tools/dcp/dcp_promote_subjects.py \
        [--src output/subjects_dcp] [--dest data/counterpoint/subjects] [--keep 32]

Reads prepared `subjects.yaml` exports or legacy `subject_prizes.yaml` files under --src (a single manifest at the root
OR a campaign tree of `<frame>/` subfolders) and copies each verbatim, with a
`provenance.json`, into the committed store under --dest/<frame>/. The committed
library is the sole store `DcpSubjectSource` draws from, so a frame must be swept
and promoted before the compose pipeline can issue it.

Thin CLI facade: the curation/serialisation lives in
subject_generator.subject_dcp_promote so it is importable and tested. No engine
imports -- promotion only reads and rewrites YAML.

A promote that would DROP a row a published piece pins is refused before anything is written:
every `subject_stem` a bundle in the shared publish/ pins from the committed library must still
resolve afterwards, in the new manifest or in the frame's pin-only store (2026-10-01: the
re-sweep of 2026-09-30 orphaned published 010's pin; subject_source_dcp_pinned).
"""
import argparse
import subprocess
from pathlib import Path

import yaml

from common.constants import SUBJECT_LIBRARY_COMMITTED
from publisher._paths import PUBLISH_DIR
from subject_generator.subject_dcp_promote import (
    PINNED_MANIFEST, discover_manifests, dropped_pins, frame_dir_of, promote_manifest,
)

_ROOT: Path = Path(__file__).resolve().parents[2]


def _git_rev() -> str:
    """The committed library's provenance stamp: the current HEAD of the src
    tree the scratch was swept from."""
    proc = subprocess.run(
        ["git", "-C", str(_ROOT), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    )
    return proc.stdout.strip()


def _published_pins() -> set[str]:
    """Every subject stem a published bundle pins from the committed library, case-folded."""
    pins: set[str] = set()
    for brief in sorted(PUBLISH_DIR.glob("*/*.brief")):
        loaded: object = yaml.safe_load(brief.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict), f"{brief} is not a YAML mapping, so it is no brief"
        stem: object = loaded.get("subject_stem")
        if stem and loaded.get("subject_library", SUBJECT_LIBRARY_COMMITTED) == SUBJECT_LIBRARY_COMMITTED:
            pins.add(str(stem).casefold())
    return pins


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Promote DCP subjects to the committed library")
    parser.add_argument("--src", type=Path,
                        default=_ROOT / "output" / "subjects_dcp",
                        help="packed run library folder or legacy sweep root")
    parser.add_argument("--dest", type=Path,
                        default=_ROOT / "data" / "counterpoint" / "subjects",
                        help="committed library root "
                             "(default: data/counterpoint/subjects)")
    args = parser.parse_args()

    manifests: list[Path] = discover_manifests(args.src)
    assert manifests, (
        f"no packed or legacy subject manifests under {args.src}; "
        f"build the export with tools/dcp/dcp_pack_subjects.py"
    )
    pins: set[str] = _published_pins()
    for manifest in manifests:   # every manifest is checked before ANY is promoted
        loaded: dict = yaml.load(manifest.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        dest: Path = args.dest / frame_dir_of(loaded["frame"])
        dropped: list[str] = dropped_pins(manifest=loaded, dest=dest, pins=pins)
        assert not dropped, (
            f"promoting {manifest} would drop {dropped} from {dest}, pinned by a published piece in "
            f"{PUBLISH_DIR}: carry each row VERBATIM into {dest / PINNED_MANIFEST} first "
            f"(subject_source_dcp_pinned names the format), then promote")
    rev: str = _git_rev()
    for manifest in manifests:
        frame_dir: str = promote_manifest(
            src=manifest, dest_root=args.dest, git_rev=rev)
        print(f"promoted {manifest} -> {args.dest / frame_dir}")


if __name__ == "__main__":
    main()
