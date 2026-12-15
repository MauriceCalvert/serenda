r"""Re-solve the countersubjects of ONE committed subject line in a 3-voice frame, and swap it into the library.

    .venv\Scripts\python.exe tools\dcp\dcp_resolve_subject.py --frame 4-4_1bar_bar_3v --subject CCOCNDXG [--dry-run]

--subject is the catalogue id (data\counterpoint\subjects.yaml) or its line stem. The line is frozen, its
countersubject re-solved and CS2 layered with the sweep's own code and library settings
(subject_generator.subject_dcp_resolve), then the frame's manifest, its _readme.csv, its provenance.json and the
catalogue are rewritten with the line's old rows swapped for the new. --dry-run solves and prints the new rows and
writes nothing to the library. The receipts land in output\resolve\<id> (scratch).

Why: the operator's ruling of 2026-12-15 -- re-solve publish 025's subject now under the off-chord price, re-sweep the
library later. A full frame is re-swept with dcp_subject_search.py, never with this.
"""
import argparse
import json
import sys
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()

import yaml

from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST
from subject_generator.subject_dcp_pool import configure_logging
from subject_generator.subject_dcp_promote import PROVENANCE_NAME
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_resolve import line_rows, replace_entry, replace_rows, resolve_rows
from subject_generator.subject_dcp_sweep_records import write_export

_ROOT: Path = Path(__file__).resolve().parents[2]
_CATALOGUE: Path = LIBRARY_ROOT.with_suffix(".yaml")
_SCRATCH: Path = _ROOT / "output" / "resolve"
_TEMPO: int = 110


def _load(path: Path) -> dict:
    assert path.is_file(), f"{path} does not exist"
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)


def _line(catalogue: dict, subject: str) -> tuple[str, str]:
    """(catalogue id, line stem) of *subject*, given as either."""
    hits: list[dict] = [entry for entry in catalogue["subjects"] if subject in (entry["id"], entry["stem"])]
    assert len(hits) == 1, f"--subject {subject!r} names {len(hits)} catalogue entries; give its id or line stem"
    return hits[0]["id"], hits[0]["stem"]


def _stamp(frame_dir: Path, *, old: str, new: str) -> None:
    """Record the swap in the frame's provenance: which line replaced which, and why."""
    path: Path = frame_dir / PROVENANCE_NAME
    provenance: dict = json.loads(path.read_text(encoding="utf-8"))
    provenance.setdefault("resolved_lines", []).append(
        {"old": old, "new": new, "by": "tools/dcp/dcp_resolve_subject.py",
         "why": "countersubject re-solved under the off-chord price (counterpoint.law_off_chord, 2026-12-15)"})
    path.write_text(json.dumps(provenance, indent=2) + chr(10), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--frame", required=True, help="the 3-voice frame folder, e.g. 4-4_1bar_bar_3v")
    parser.add_argument("--subject", required=True, help="the catalogue id (e.g. CCOCNDXG) or its line stem")
    parser.add_argument("--dry-run", action="store_true", help="solve and print the new rows; write no library file")
    args = parser.parse_args()
    assert args.frame not in (".", "..") and "/" not in args.frame and "\\" not in args.frame, (
        f"--frame {args.frame!r} must be a frame folder name, not a path")
    configure_logging(log_file=None)
    frame_dir: Path = LIBRARY_ROOT / args.frame
    manifest: dict = _load(frame_dir / PRIZES_MANIFEST)
    catalogue: dict = _load(_CATALOGUE)
    entry_id, line = _line(catalogue, args.subject)
    scratch: Path = _SCRATCH / entry_id
    assert not scratch.exists() or not any(scratch.iterdir()), (
        f"{scratch} is not empty: remove it (Remove-Item -Recurse -Force {scratch}) and re-run")
    rows: list[dict] = resolve_rows(row=line_rows(manifest, line)[0], frame=manifest["frame"], scratch=scratch,
                                    tempo=_TEMPO)
    assert rows, f"line {entry_id}'s re-solved pair admits no third line: its old rows stay"
    print(yaml.safe_dump({"rows": rows}, sort_keys=False), flush=True)
    if args.dry_run:
        return
    new_line: str = "_".join(rows[0]["stem"].split("_")[:4])
    write_export(frame_dir / PRIZES_MANIFEST, replace_rows(manifest, line, rows))
    write_export(_CATALOGUE, replace_entry(catalogue, line, manifest["frame"], rows))
    write_frame_readme(frame_dir=frame_dir)
    _stamp(frame_dir, old=line, new=new_line)
    new_id: str = next(entry["id"] for entry in _load(_CATALOGUE)["subjects"] if entry["stem"] == new_line)
    print(f"{entry_id} -> {new_id}: {len(rows)} row(s) written to {frame_dir.name} and the catalogue", flush=True)


if __name__ == "__main__":
    main()
