"""Extract Bach's Baroque contemporaries from all.db into compact opening DBs.

The dedicated corpus has only two Baroque composers (Bach, Scarlatti); the
rest (Haydn/Mozart/Liszt) are Classical/Romantic, so "distinctive vs baseline"
mostly means "distinctive vs a later era" -- it surfaces generic Baroque traits,
not Bachian ones. all.db carries Bach's actual contemporaries (Handel, Vivaldi,
Telemann, ...), so we lift each into corpus/<name>.db (openings only) to form a
real Baroque baseline.

all.db's path is a CLI arg (it lives outside serenda); only the vendored
extracts under corpus/ are used at runtime, so nothing committed points outside.

    PYTHONPATH=. <barok-venv>/python tools/build_baroque.py D:/projects/Barok/barok/db/all.db
"""
import os
import sqlite3
import sys
from typing import Dict, List

from tools.build_mini import build_subset

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.join(_HERE, "..", "corpus")
_N_NOTES = 64

# High-Baroque instrumental composers (Bach's contemporaries), by tComposer.Surname.
# Scarlatti already has a full dedicated DB, so it is not re-extracted here.
_TARGETS: Dict[str, str] = {
    "handel": "Handel",
    "vivaldi": "Vivaldi",
    "telemann": "Telemann",
    "purcell": "Purcell",
    "pachelbel": "Pachelbel",
    "corelli": "Corelli",
    "rameau": "Rameau",
}


def _piece_ids(all_db: str, surname: str) -> List[int]:
    con = sqlite3.connect(f"file:{all_db}?mode=ro", uri=True)
    rows = con.execute(
        "SELECT p.ID FROM tPiece p JOIN tComposer c ON p.composer = c.ID "
        "WHERE c.Surname = ?",
        (surname,),
    ).fetchall()
    con.close()
    return [r[0] for r in rows]


def main() -> None:
    assert len(sys.argv) == 2, "usage: build_baroque.py <path-to-all.db>"
    all_db = sys.argv[1]
    assert os.path.exists(all_db), f"all.db not found: {all_db}"
    corpus = os.path.normpath(_CORPUS)
    for name, surname in _TARGETS.items():
        ids = _piece_ids(all_db, surname)
        if not ids:
            print(f"{name}: no pieces found for surname '{surname}' -- skipped")
            continue
        build_subset(all_db, os.path.join(corpus, f"{name}.db"), ids, _N_NOTES)


if __name__ == "__main__":
    main()
