"""Build a flat library export from one sweep's durable subject receipts."""
import argparse
from pathlib import Path

import yaml

from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, LIBRARY_EXPORT, SWEEP_RECORD, write_export


def pack_frame(record: Path, dest: Path) -> bool:
    """Keep every certified combination, in stable receipt order."""
    sweep = yaml.safe_load(record.read_text(encoding="utf-8"))
    candidates = record.parent / CANDIDATE_DIR
    rows: list[dict] = []
    for receipt in sorted(candidates.glob("candidate_*.yaml")):
        assert receipt.with_suffix(".mid").is_file(), f"missing MIDI for {receipt}"
        result = yaml.safe_load(receipt.read_text(encoding="utf-8"))
        assert result["combinations"] or result.get("subject"), f"no certified combinations in {receipt}"
        rows.extend(result["combinations"])
    if not rows:
        return False
    assert len({row["stem"] for row in rows}) == len(rows), f"duplicate combinations in {record.parent}"
    write_export(dest / LIBRARY_EXPORT, {**sweep, "subjects": rows, "listed_in_manifest": len(rows)})
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="A run directory under output/subjectgen")
    parser.add_argument("--out", type=Path, help="Export directory (default: <run>/library)")
    args = parser.parse_args()
    records = sorted(args.run.glob(f"*/{SWEEP_RECORD}"))
    assert records, f"no sweep frames at {args.run}"
    target = args.out or args.run / "library"
    exported = sum(pack_frame(record, target / record.parent.name) for record in records)
    assert exported, f"no certified combinations in {args.run}"
    print(f"Exported {exported} frame(s) to {target}", flush=True)


if __name__ == "__main__":
    main()
