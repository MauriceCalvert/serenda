"""Write BARE-SUBJECT sheets for Bob's blind reads (subject_quality_first.md P1 and verification 8a).

Each selected manifest row becomes ONE single-track `.note`: the subject alone, as its demo sounds it
(midi.subject_line_sheet), named by an UNGUESSABLE token. The key that maps a token back to its row goes to a CSV
OUTSIDE the read folder -- a key inside it is refused, and the folder must start empty, so it holds one draw's
sheets and nothing else. The read is blind to the manifest, the frame, the rank and the fault ledger; the key
carries all four (the ledger's live recount, the head class and the note count) for whoever scores the answers.

Two selections:
    --manifest M --span {prizes,subjects} --first N   the first N rows of one span of one manifest
    --rows CSV                                         the rows a CSV names by `manifest,stem` (a stem listed in
                                                       either span); any further column rides into the key

Usage (from the checkout root, with its own venv python):
    .venv\\Scripts\\python.exe tools\\bob_subject_sheet.py --manifest <subject_prizes.yaml> --span subjects
        --first 12 --out <read folder> --key <key.csv outside it>
    .venv\\Scripts\\python.exe tools\\bob_subject_sheet.py --rows <rows.csv> --out <read folder> --key <key.csv>

Tokens are drawn without replacement from the operating system's entropy (random.SystemRandom), so neither a
file's name nor the folder's order says where its row stood; a test passes a seeded rng instead.
"""
import argparse
import csv
import os
import random
import sys
from collections.abc import Sequence
from pathlib import Path

# Cap BLAS threading BEFORE the engine loads, as every sibling tool does.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import yaml

from counterpoint.gesture_source import classify
from exordium.exordium_writer import NOTE_WRITER
from midi.subject_line_sheet import subject_alone_rows
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_faults import subject_faults

SPANS: tuple[str, ...] = ("prizes", "subjects")
KEY_COLUMNS: tuple[str, ...] = ("token", "manifest", "stem", "head_class", "notes", "faults")
_TOKEN_HEX_DIGITS: int = 12   # 48 bits per token
_HEX_RADIX: int = 16
_FAULT_SEPARATOR: str = ";"

# One sheet to write: its manifest, the manifest's frame header, the row, and the columns carried into the key.
Job = tuple[Path, dict, dict, dict[str, str]]


def load_manifest(path: Path) -> dict:
    """A DCP manifest (subject_prizes.yaml), refused unless it carries its frame header."""
    assert path.is_file(), f"{path}: no such manifest -- name a subject_prizes.yaml under data/counterpoint/subjects/"
    data: object = yaml.load(path.read_text(encoding="ascii"), Loader=yaml.CSafeLoader)
    assert isinstance(data, dict) and data.get("frame"), f"{path}: not a DCP manifest (no `frame:` header)"
    return data


def span_jobs(*, manifest: Path, span: str, first: int) -> list[Job]:
    """The first *first* rows of *span* of *manifest*; a span shorter than that is refused."""
    data: dict = load_manifest(manifest)
    rows: list[dict] = list(data.get(span) or [])[:first]
    assert first > 0 and len(rows) == first, f"{manifest}: --first {first}, but its {span} span has {len(rows)}"
    return [(manifest, data["frame"], row, {}) for row in rows]


def csv_jobs(rows_csv: Path) -> list[Job]:
    """The rows *rows_csv* names by `manifest,stem`, in its order; its other columns ride into the key."""
    with rows_csv.open(newline="", encoding="utf-8") as handle:
        wanted: list[dict[str, str]] = list(csv.DictReader(handle))
    assert wanted and {"manifest", "stem"} <= set(wanted[0]), f"{rows_csv}: needs a manifest,stem header and rows"
    clash: set[str] = (set(wanted[0]) - {"manifest", "stem"}) & set(KEY_COLUMNS)
    assert not clash, f"{rows_csv}: columns {sorted(clash)} are the key's own; rename them"
    manifests: dict[str, dict] = {name: load_manifest(Path(name))
                                  for name in dict.fromkeys(w["manifest"] for w in wanted)}
    named: dict[str, dict[str, dict]] = {
        name: {str(row.get("stem")): row for span in SPANS for row in data.get(span) or []}
        for name, data in manifests.items()}
    missing: list[str] = [f"{w['manifest']}:{w['stem']}" for w in wanted if w["stem"] not in named[w["manifest"]]]
    assert not missing, f"{rows_csv}: no such row(s) {missing} -- a stem is a finalized row's `stem:`"
    return [(Path(w["manifest"]), manifests[w["manifest"]]["frame"], named[w["manifest"]][w["stem"]],
             {k: v for k, v in w.items() if k not in ("manifest", "stem")}) for w in wanted]


def key_row(*, token: str, job: Job) -> dict[str, str]:
    """The key's line for one sheet: its row's identity, head class, note count and live ledger recount."""
    manifest, _frame, row, carried = job
    levels: list[int] = [int(level) for level in row["subject_pitch_levels"]]
    faults: tuple[str, ...] = subject_faults(pitch_levels=levels, alteration=row.get("subject_alteration"))
    return {"token": token, "manifest": manifest.as_posix(), "stem": str(row["stem"]),
            "head_class": classify(tuple(levels[:int(row["kopfmotiv_notes"])])), "notes": str(len(levels)),
            "faults": _FAULT_SEPARATOR.join(faults), **carried}


def write_sheets(*, jobs: Sequence[Job], out_dir: Path, key_path: Path, rng: random.Random) -> list[Path]:
    """Write one `<token>.note` per job into the empty *out_dir* and the key to *key_path* outside it."""
    assert jobs, "nothing selected: no row to write"
    assert not key_path.resolve().is_relative_to(out_dir.resolve()), (
        f"--key {key_path} lies inside the read folder {out_dir}: the key goes OUTSIDE it, or the read is not blind")
    assert not key_path.exists(), f"{key_path} exists: bob_subject_sheet never overwrites a key"
    assert not out_dir.exists() or not any(out_dir.iterdir()), (
        f"{out_dir} is not empty: a read folder holds one draw's sheets and nothing else -- pick a new folder")
    identities: list[tuple[Path, str]] = [(manifest.resolve(), str(row["stem"])) for manifest, _f, row, _c in jobs]
    assert len(set(identities)) == len(identities), "a row is selected twice; select each row once"
    tokens: list[str] = [f"{draw:0{_TOKEN_HEX_DIGITS}x}"
                         for draw in rng.sample(range(_HEX_RADIX ** _TOKEN_HEX_DIGITS), len(jobs))]
    out_dir.mkdir(parents=True, exist_ok=True)
    for token, (_manifest, frame, row, _carried) in zip(tokens, jobs):
        pair, brief = pair_from_survivor(row=row, frame=frame)
        NOTE_WRITER.write_note(events=subject_alone_rows(pair, brief), metre=tuple(pair.metre),
                               path=out_dir / f"{token}.note")
    key_rows: list[dict[str, str]] = [key_row(token=token, job=job) for token, job in zip(tokens, jobs)]
    key_path.parent.mkdir(parents=True, exist_ok=True)
    with key_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(key_rows[0]))
        writer.writeheader()
        writer.writerows(key_rows)
    return [out_dir / f"{token}.note" for token in tokens]


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Write bare-subject sheets for a blind read, and their key.")
    parser.add_argument("--manifest", type=Path, help="a subject_prizes.yaml (with --span and --first)")
    parser.add_argument("--span", choices=SPANS, help="which span of --manifest")
    parser.add_argument("--first", type=int, help="how many rows from the top of --span")
    parser.add_argument("--rows", type=Path, help="a CSV naming rows by manifest,stem (instead of --manifest)")
    parser.add_argument("--out", type=Path, required=True, help="the read folder: new or empty")
    parser.add_argument("--key", type=Path, required=True, help="the key CSV, OUTSIDE --out")
    args = parser.parse_args(argv)
    given: list[bool] = [value is not None for value in (args.manifest, args.span, args.first)]
    assert (all(given) and args.rows is None) or (not any(given) and args.rows is not None), (
        "select with EITHER --manifest M --span {prizes,subjects} --first N OR --rows CSV")
    jobs: list[Job] = (span_jobs(manifest=args.manifest, span=args.span, first=args.first) if all(given)
                       else csv_jobs(args.rows))
    sheets: list[Path] = write_sheets(jobs=jobs, out_dir=args.out, key_path=args.key, rng=random.SystemRandom())
    print(f"{len(sheets)} sheet(s) written to {args.out}; key at {args.key}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
