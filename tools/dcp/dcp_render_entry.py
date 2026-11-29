"""Render DCP sweep manifest rows to the demo family (.mid/.note/.pdf/.yaml)
WITHOUT re-solving.

Any manifest written by the current sweep (it carries the realisable lines, the
harmonic skeleton and the frame header) can be rendered row-by-row in a second per
file -- including a killed or still-running run's manifest. A manifest predating the
realisable lines is refused with the fix named; one predating only the skeleton field
still renders .mid/.note/.pdf, skipping the .yaml with a warning.

Three selections. `--prizes N` / `--ranked N` take the first N rows of either span and
name them by position (`prize00_Am_s1000`); `--stem NAME` takes the row a manifest names
NAME and keeps that name (since 2026-09-29 every sweep manifest, killed or complete, names
every row by its rank; only a legacy killed manifest carries null stems). `--committed` re-renders, IN PLACE and under
their own names, exactly the rows whose demo is committed beside the manifest -- the
one step a change to the demo renderer (midi.subject_demo) owes the committed library,
whose demos are otherwise the old renderer's until the frame is next re-swept.

Usage (from the repo root, with the checkout's .venv python):
    .venv/Scripts/python tools/dcp/dcp_render_entry.py output/subjects_dcp/subject_prizes.yaml --prizes 10
    .venv/Scripts/python tools/dcp/dcp_render_entry.py <manifest> --ranked 5 --out d:/downloads
    .venv/Scripts/python tools/dcp/dcp_render_entry.py <manifest> --stem prize_Am_15_193 --out d:/downloads
    .venv/Scripts/python tools/dcp/dcp_render_entry.py <manifest> --committed
"""
import sys
import argparse
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # BEFORE the engine loads, as every sibling tool does


def _named_rows(data: dict) -> dict[str, dict]:
    """Every row of both spans that a finalized manifest names, by its stem. A row listed in
    both spans carries one stem, so it is one entry."""
    rows: dict[str, dict] = {}
    for row in (data.get("prizes") or []) + (data.get("subjects") or []):
        if row.get("stem"):
            rows[str(row["stem"])] = row
    return rows


def _select(data: dict, args: argparse.Namespace) -> list[tuple[str, dict]]:
    """The (stem, row) jobs the arguments select, in span order."""
    jobs: list[tuple[str, dict]] = []
    for i, row in enumerate((data.get("prizes") or [])[:args.prizes]):
        jobs.append((f"prize{i:02d}_{row['home_mode']}_s{row['seed']}", row))
    for i, row in enumerate((data.get("subjects") or [])[:args.ranked]):
        jobs.append((f"rank{i:02d}_{row['home_mode']}_s{row['seed']}", row))
    named: dict[str, dict] = _named_rows(data)
    unknown: list[str] = [s for s in args.stem if s not in named]
    assert not unknown, (
        f"{args.manifest} names no row {unknown}: a stem is a named row's `stem:` "
        f"(see its _readme.csv); a sweep names every row at every manifest rewrite, killed "
        f"or complete, and only a legacy manifest (every row `stem: null`) names none -- run "
        f"tools/dcp/dcp_finalize_manifest.py on it first")
    jobs.extend((s, named[s]) for s in args.stem)
    if args.committed:
        jobs.extend((s, row) for s, row in named.items()
                    if (args.manifest.parent / f"{s}.mid").is_file())
    return jobs


def _differs(fresh: Path, committed: Path) -> bool:
    """Whether a fresh render's file differs from the committed one -- present on one side
    only counts as differing."""
    if fresh.is_file() != committed.is_file():
        return True
    return fresh.is_file() and fresh.read_bytes() != committed.read_bytes()


def _refresh_committed(jobs: list[tuple[str, dict]], frame: dict | None, dest: Path,
                       tempo: int) -> int:
    """Re-render each committed demo aside and copy its family over the committed one only
    where a SOUNDING file moved; return how many were replaced.

    Keyed on `.mid`, `.note` and the `.yaml` row-file, never on the `.pdf`: Ghostscript stamps
    every engraving with its creation date and a fresh /ID, so a re-engraved PDF never matches
    and comparing it would rewrite every committed PDF on every run. A change that moves ONLY
    the engraving (output.subject_demo_pdf) is therefore not refreshed here -- re-promote the
    frame for that. The `.ly` the engraver leaves beside its PDF stays in the scratch folder:
    the committed library holds the demo suffixes only (subject_dcp_promote.DEMO_SUFFIXES)."""
    import shutil
    import tempfile
    from subject_generator.subject_dcp_promote import DEMO_SUFFIXES
    from subject_generator.subject_dcp_render import render_survivor
    replaced: int = 0
    with tempfile.TemporaryDirectory() as tmp:
        for stem, row in jobs:
            render_survivor(row=row, frame=frame, out_dir=Path(tmp), stem=stem, tempo=tempo)
            moved: bool = any(_differs(Path(tmp) / f"{stem}{sfx}", dest / f"{stem}{sfx}")
                              for sfx in (".mid", ".note", ".yaml"))
            if not moved:
                continue
            for sfx in DEMO_SUFFIXES:
                if (Path(tmp) / f"{stem}{sfx}").is_file():
                    shutil.copy2(Path(tmp) / f"{stem}{sfx}", dest / f"{stem}{sfx}")
            print(f"refreshed {dest / stem}")
            replaced += 1
    return replaced


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render DCP manifest rows to .mid/.note (no re-solve)")
    parser.add_argument("manifest", type=Path, help="subject_prizes.yaml")
    parser.add_argument("--prizes", type=int, default=0,
                        help="Render the first N prize rows (default: 0)")
    parser.add_argument("--ranked", type=int, default=0,
                        help="Render the first N ranked survivor rows (default: 0)")
    parser.add_argument("--stem", action="append", default=[],
                        help="Render the row a finalized manifest names STEM (repeatable)")
    parser.add_argument("--committed", action="store_true",
                        help="Re-render IN PLACE every row whose demo is committed beside "
                             "the manifest, under its own stem")
    parser.add_argument("--out", type=Path, default=None,
                        help="Output directory (default: <manifest dir>/renders)")
    parser.add_argument("--tempo", type=int, default=110, help="Demo tempo BPM")
    args = parser.parse_args()
    assert args.prizes > 0 or args.ranked > 0 or args.stem or args.committed, (
        "nothing selected: pass --prizes N, --ranked N, --stem NAME or --committed")
    assert not (args.committed and (args.out is not None or args.prizes or args.ranked
                                    or args.stem)), (
        "--committed re-renders the committed demos IN PLACE and alone: drop --out, "
        "--prizes, --ranked and --stem, or drop --committed to render elsewhere")

    import yaml
    from subject_generator.subject_dcp_render import render_survivor
    data: dict = yaml.load(args.manifest.read_text(encoding="ascii"), Loader=yaml.CSafeLoader)
    frame: dict | None = data.get("frame")
    jobs: list[tuple[str, dict]] = _select(data=data, args=args)
    assert jobs, "the manifest has no rows in the selected spans"
    if args.committed:
        replaced: int = _refresh_committed(jobs=jobs, frame=frame, dest=args.manifest.parent,
                                           tempo=args.tempo)
        print(f"{replaced} of {len(jobs)} committed demo(s) moved and were replaced")
        return
    out: Path = args.out if args.out is not None else args.manifest.parent / "renders"
    for stem, row in jobs:
        paths = render_survivor(row=row, frame=frame, out_dir=out,
                                stem=stem, tempo=args.tempo)
        print(f"wrote {paths[0]}")
    print(f"{len(jobs)} row(s) rendered to {out}")


if __name__ == "__main__":
    main()
