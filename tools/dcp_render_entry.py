"""Render DCP sweep manifest rows to the demo family (.mid/.note/.pdf/.yaml)
WITHOUT re-solving.

Any manifest written by the current sweep (it carries the realisable lines, the
harmonic skeleton and the frame header) can be rendered row-by-row in a second per
file -- including a killed or still-running run's manifest. A manifest predating the
realisable lines is refused with the fix named; one predating only the skeleton field
still renders .mid/.note/.pdf, skipping the .yaml with a warning.

Usage (from the repo root, with the checkout's .venv python):
    .venv/Scripts/python tools/dcp_render_entry.py output/subjects_dcp/subject_prizes.yaml --prizes 10
    .venv/Scripts/python tools/dcp_render_entry.py <manifest> --ranked 5 --out d:/downloads
"""
import argparse
import os
from pathlib import Path

# Cap BLAS threading BEFORE the engine loads, as every sibling tool does.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render DCP manifest rows to .mid/.note (no re-solve)")
    parser.add_argument("manifest", type=Path, help="subject_prizes.yaml")
    parser.add_argument("--prizes", type=int, default=0,
                        help="Render the first N prize rows (default: 0)")
    parser.add_argument("--ranked", type=int, default=0,
                        help="Render the first N ranked survivor rows (default: 0)")
    parser.add_argument("--out", type=Path, default=None,
                        help="Output directory (default: <manifest dir>/renders)")
    parser.add_argument("--tempo", type=int, default=110, help="Demo tempo BPM")
    args = parser.parse_args()
    assert args.prizes > 0 or args.ranked > 0, (
        "nothing selected: pass --prizes N and/or --ranked N"
    )

    import yaml
    from subject_generator.subject_dcp_render import render_survivor
    data: dict = yaml.safe_load(args.manifest.read_text(encoding="ascii"))
    frame: dict | None = data.get("frame")
    out: Path = args.out if args.out is not None else args.manifest.parent / "renders"
    jobs: list[tuple[str, dict]] = []
    prizes: list[dict] = data.get("prizes") or []
    for i, row in enumerate(prizes[:args.prizes]):
        jobs.append((f"prize{i:02d}_{row['home_mode']}_s{row['seed']}", row))
    subjects: list[dict] = data.get("subjects") or []
    for i, row in enumerate(subjects[:args.ranked]):
        jobs.append((f"rank{i:02d}_{row['home_mode']}_s{row['seed']}", row))
    assert jobs, "the manifest has no rows in the selected spans"
    for stem, row in jobs:
        paths = render_survivor(row=row, frame=frame, out_dir=out,
                                stem=stem, tempo=args.tempo)
        print(f"wrote {paths[0]}")
    print(f"{len(jobs)} row(s) rendered to {out}")


if __name__ == "__main__":
    main()
