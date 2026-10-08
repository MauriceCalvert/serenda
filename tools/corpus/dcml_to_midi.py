r"""Write the DCML source roots: every row of `dcml_sources.yaml` as one MIDI file (dcml_programme.md S1).

    .venv\Scripts\python.exe tools\corpus\dcml_to_midi.py --dcml <DCML corpora root> --out <dir>
        [--db canonical|scarlatti] [--table tools\corpus\dcml_sources.yaml]

`--dcml` holds the corpora as downloaded (`bach_en_fr_suites-main`, `scarlatti_sonatas-main`, ...);
`--out` receives one flat folder per database, `<out>\<db>\`, which is that database's DCML source
root for the build (`--dcml` of `build_canonical.cmd`). The output is DCML's text in another
format, so it lives OUTSIDE the repository like the corpora (CC BY-NC-SA 4.0).

Deterministic: the same corpora and table write the same bytes. A folder holding a `.mid` the
table does not name is refused, so a stale file can never ride into a build unseen.
"""
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

import yaml

from dcml_midi_write import midi_file
from dcml_movement_read import read_movement
from dcml_place import lay_out

_TABLE = Path(__file__).resolve().parent / "dcml_sources.yaml"
_FILE = re.compile(r"dcml_(bwv\d{4}|k\d{3})_\d{2}\.mid")
_ROW_KEYS = frozenset({"file", "db", "corpus", "catalog", "number", "ordinal", "program", "parts"})


def main() -> None:
    args = _parse()
    rows = [r for r in _rows(Path(args.table)) if args.db in ("", r["db"])]
    for db in sorted({r["db"] for r in rows}):
        _write_root(Path(args.dcml), Path(args.out) / db, [r for r in rows if r["db"] == db])


def _parse() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dcml", required=True, help="the folder holding the DCML corpora")
    ap.add_argument("--out", required=True, help="receives <out>/<db>/dcml_*.mid")
    ap.add_argument("--db", default="", choices=("", "canonical", "scarlatti"))
    ap.add_argument("--table", default=str(_TABLE))
    return ap.parse_args()


def _rows(path: Path) -> list[dict]:
    rows = yaml.safe_load(path.read_text(encoding="utf-8"))["movements"]
    for row in rows:
        assert set(row) == _ROW_KEYS, f"{path}: row {row} must hold exactly {sorted(_ROW_KEYS)}"
        assert _FILE.fullmatch(row["file"]), f"{path}: file {row['file']!r} is not dcml_bwvNNNN_NN.mid / dcml_kNNN_NN.mid"
    files = [r["file"] for r in rows]
    assert len(files) == len(set(files)), f"{path}: a file is named twice"
    return rows


def _write_root(dcml: Path, out: Path, rows: list[dict]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    named = {r["file"] for r in rows}
    stray = sorted(n for n in os.listdir(out) if n.lower().endswith(".mid") and n not in named)
    assert not stray, f"{out} holds {stray}, which the table does not name: remove them or add rows"
    for row in rows:
        root = _corpus(dcml, row["corpus"])
        parts = [read_movement(root, name) for name in row["parts"]]
        title = f"{row['catalog']} {row['number']}/{row['ordinal']} from DCML {' + '.join(row['parts'])}"
        midi_file(parts, lay_out(parts), program=int(row["program"]), title=title).save(out / row["file"])
    print(f"{out}: {len(rows)} files")


def _corpus(dcml: Path, name: str) -> Path:
    """A corpus as downloaded from GitHub carries a `-main` suffix; either spelling is accepted."""
    found = [p for p in (dcml / name, dcml / f"{name}-main") if p.is_dir()]
    assert len(found) == 1, f"DCML corpus {name!r}: expected exactly one of {name}, {name}-main under {dcml}"
    return found[0]


if __name__ == "__main__":
    main()
