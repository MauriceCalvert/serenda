"""Finalize a DCP sweep manifest: render its prize demos under their rank names, name any
unnamed row by its rank, and (re)write the `_readme.csv` index -- all from the manifest
alone, no re-solve.

A sweep killed before its final stage leaves a manifest whose rows are named by their rank
(the sweep's incremental rewrite names every row) but no demo files and no csv (both are
written once, at the end). This completes it so the frame can be promoted
(tools/dcp/dcp_promote_subjects.py) with matching demo filenames and index. A LEGACY killed
manifest (every row `stem: null`) is named where the rank is in the file and refused, with
the fix named, where it is not (an unlisted grail under the quality-first order). A frame
whose prize demos are all present re-renders nothing and only names any unnamed rows.

Usage (from the repo root, with the checkout's .venv python):
    .venv/Scripts/python tools/dcp/dcp_finalize_manifest.py output/subjects_dcp/4-4_1bar_bar
    .venv/Scripts/python tools/dcp/dcp_finalize_manifest.py <manifest-or-frame-dir> --tempo 110

Thin CLI facade: the render/stamp/index logic lives in
subject_generator.subject_dcp_finalize so it is importable and tested. Engine imports
stay behind the BLAS cap below, as every sibling tool does.
"""
import sys
import argparse
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Finalize a killed-run DCP manifest (render prizes, stamp stems, index)")
    parser.add_argument(
        "target", type=Path,
        help="the frame dir holding subject_prizes.yaml, or the manifest file itself")
    parser.add_argument("--tempo", type=int, default=110, help="Demo tempo BPM")
    args = parser.parse_args()

    from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
    from subject_generator.subject_dcp_finalize import finalize_manifest
    manifest_path: Path = (
        args.target if args.target.is_file() else args.target / PRIZES_MANIFEST)
    assert manifest_path.is_file(), (
        f"no manifest at {manifest_path} -- pass a frame dir or the "
        f"{PRIZES_MANIFEST} file (run tools/dcp/dcp_subject_search.py first)"
    )
    count: int = finalize_manifest(manifest_path=manifest_path, tempo=args.tempo)
    print(f"finalized {count} prize(s) -> {manifest_path.parent}")


if __name__ == "__main__":
    main()
