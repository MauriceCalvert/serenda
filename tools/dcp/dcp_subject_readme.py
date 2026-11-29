"""Write the per-frame `_readme.csv` index for committed DCP subject frames.

    .venv/Scripts/python tools/dcp/dcp_subject_readme.py \
        [--dest data/counterpoint/subjects] [--frame 4-4_1bar_bar_2v]

For each frame directory under --dest that holds a `subject_prizes.yaml` manifest,
writes a `_readme.csv` beside it -- one row per library row (the `subjects:` span in
ranked order, then the prizes not listed there), columns:
name, prize, listed, notes, csnotes, ambitus, leap3, leap5, shortest, longest,
inv8, inv10, inv12, strettos, stretto_richness, grail_quality, inversions, faults
(the listener-fault ledger's ids for the subject line, space-separated, counted
live from the row; empty when fault-free -- subject_quality_first.md P8).

Promotion (tools/dcp/dcp_promote_subjects.py) already regenerates this on every
promote; this thin facade re-indexes an already-committed library in place
without re-promoting. The curation/serialisation lives in
subject_generator.subject_dcp_readme so it is importable and tested.
"""
import argparse
from pathlib import Path

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_readme import write_frame_readme

_ROOT: Path = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write _readme.csv for committed DCP subject frames")
    parser.add_argument("--dest", type=Path,
                        default=_ROOT / "data" / "counterpoint" / "subjects",
                        help="committed library root "
                             "(default: data/counterpoint/subjects)")
    parser.add_argument("--frame", type=str, default=None,
                        help="only this frame subfolder (default: every frame "
                             "with a manifest)")
    args = parser.parse_args()

    if args.frame is not None:
        frames: list[Path] = [args.dest / args.frame]
    else:
        frames = sorted(
            m.parent for m in args.dest.glob(f"*/{PRIZES_MANIFEST}"))
    assert frames, (
        f"no {args.dest}/*/{PRIZES_MANIFEST} to index -- promote a frame first "
        f"(tools/dcp/dcp_promote_subjects.py)"
    )
    for frame_dir in frames:
        count: int = write_frame_readme(frame_dir=frame_dir)
        print(f"indexed {count} library rows -> {frame_dir / '_readme.csv'}")


if __name__ == "__main__":
    main()
