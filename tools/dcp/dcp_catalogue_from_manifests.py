r"""Add the committed three-voice frames to the flat subjects.yaml, from their manifests (one-shot).

    .venv\Scripts\python.exe tools\dcp\dcp_catalogue_from_manifests.py [--out data\counterpoint\subjects.yaml] [--dry-run]

Every row of each `*_3v` manifest under data\counterpoint\subjects is grouped by the subject line it combines, certified
as a sweep's audition would be (the best-ranked combination that builds a clean audition names the devices; a subject
with none keeps `devices: 0`), and merged into the catalogue: a line already there gains its three-voice frame record.
Re-running replaces those records. Thin CLI facade over subject_generator.subject_dcp_manifest_catalogue; the file is
written whole and atomically."""
import argparse
from multiprocessing import Pool
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import LIBRARY_ROOT
from subject_generator.subject_dcp_manifest_catalogue import (
    by_subject, convert_subject, manifest_rows, merge_entries)
from subject_generator.subject_dcp_sweep_records import write_export

_WORKERS: int = 16
_CHUNK: int = 20
_MANIFEST: str = "subject_prizes.yaml"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=LIBRARY_ROOT.with_suffix(".yaml"), help="The catalogue to update")
    parser.add_argument("--dry-run", action="store_true", help="Report the devices per frame and write nothing")
    args = parser.parse_args()
    catalogue = yaml.load(args.out.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    converted: list[dict] = []
    sources: list[str] = []
    for path in sorted(LIBRARY_ROOT.glob(f"*_3v/{_MANIFEST}")):
        manifest = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        jobs = [(stem, rows, manifest["frame"]) for stem, rows in by_subject(manifest_rows(manifest)).items()]
        with Pool(_WORKERS) as pool:
            entries = pool.starmap(convert_subject, jobs, chunksize=_CHUNK)
        zero = sum(entry["frames"][0]["devices"] == 0 for entry in entries)
        print(f"{path.parent.name}: {len(entries)} subjects, {zero} with no device", flush=True)
        converted += entries
        sources.append(f"manifest:{path.parent.name}")
    if args.dry_run:
        return
    merged = merge_entries(catalogue, converted, sources=sources)
    write_export(args.out, merged)
    print(f"Wrote {merged['subject_count']} subject(s), {merged['frame_count']} frame record(s) to {args.out}", flush=True)


if __name__ == "__main__":
    main()
