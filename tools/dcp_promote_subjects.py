"""Promote DCP search survivors into the committed subject library.

    .venv/Scripts/python tools/dcp_promote_subjects.py \
        [--src output/subjects_dcp] [--dest data/counterpoint/subjects] [--keep 32]

Reads every `subject_prizes.yaml` under --src (a single manifest at the root
OR a campaign tree of `<frame>/` subfolders) and copies each verbatim, with a
`provenance.json`, into the committed store under --dest/<frame>/. The committed
library is the sole store `DcpSubjectSource` draws from, so a frame must be swept
and promoted before the compose pipeline can issue it.

Thin CLI facade: the curation/serialisation lives in
subject_generator.subject_dcp_promote so it is importable and tested. No engine
imports -- promotion only reads and rewrites YAML.
"""
import argparse
import subprocess
from pathlib import Path

from subject_generator.subject_dcp_promote import (
    PRIZES_MANIFEST, discover_manifests, promote_manifest,
)

_ROOT: Path = Path(__file__).resolve().parent.parent


def _git_rev() -> str:
    """The committed library's provenance stamp: the current HEAD of the src
    tree the scratch was swept from."""
    proc = subprocess.run(
        ["git", "-C", str(_ROOT), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    )
    return proc.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Promote DCP subjects to the committed library")
    parser.add_argument("--src", type=Path,
                        default=_ROOT / "output" / "subjects_dcp",
                        help="scratch sweep root (default: output/subjects_dcp)")
    parser.add_argument("--dest", type=Path,
                        default=_ROOT / "data" / "counterpoint" / "subjects",
                        help="committed library root "
                             "(default: data/counterpoint/subjects)")
    args = parser.parse_args()

    manifests: list[Path] = discover_manifests(args.src)
    assert manifests, (
        f"no {args.src}/**/{PRIZES_MANIFEST} to promote -- run "
        f"tools/dcp_subject_search.py first"
    )
    rev: str = _git_rev()
    for manifest in manifests:
        frame_dir: str = promote_manifest(
            src=manifest, dest_root=args.dest, git_rev=rev)
        print(f"promoted {manifest} -> {args.dest / frame_dir}")


if __name__ == "__main__":
    main()
