"""Extract Bach's Baroque contemporaries from all.db into compact opening DBs.

The dedicated corpus has only two Baroque composers (Bach, Scarlatti); the
rest (Haydn/Mozart/Liszt) are Classical/Romantic, so "distinctive vs baseline"
mostly means "distinctive vs a later era" -- it surfaces generic Baroque traits,
not Bachian ones. all.db carries Bach's actual contemporaries (Handel, Vivaldi,
Telemann, ...), so we lift each into corpus/<name>.db (openings only) to form a
real Baroque baseline.

all.db's path is a CLI arg (it lives outside serenda); only the vendored
extracts under corpus/ are used at runtime, so nothing committed points outside.
Each extract is a FULL copy of every piece by default -- the same depth as the
dedicated bach/scarlatti DBs -- so whole-piece analysis (form, development) is
available on demand, not just the opening. Pass --notes N to keep only the first
N notes per piece (a shallow opening-only baseline); omit it for full pieces.

    PYTHONPATH=. <barok-venv>/python tools/build_baroque.py D:/projects/Barok/barok/db/all.db
    PYTHONPATH=. <barok-venv>/python tools/build_baroque.py all.db --notes 128 --corpus DIR
"""
import argparse
import logging
import os
import sqlite3
from typing import Dict, List, Optional

from corpus.tools.build_mini import build_subset

logger = logging.getLogger("build_baroque")

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "corpus"))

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


def build_baroque(all_db: str, corpus_dir: str, n_notes: Optional[int]) -> None:
    """Extract each contemporary into corpus_dir/<name>.db -- full pieces when
    n_notes is None, else the first n_notes per piece."""
    assert os.path.exists(all_db), f"all.db not found: {all_db}"
    assert not any(k.lower() == "bach" for k in _TARGETS), (
        "bach.db is retired read-only for provenance (canonical_corpus_spec.md section 12) "
        "and must never be an extraction target; remove it from _TARGETS."
    )
    for name, surname in _TARGETS.items():
        ids = _piece_ids(all_db, surname)
        if not ids:
            logger.warning("%s: no pieces for surname '%s' -- skipped", name, surname)
            continue
        build_subset(all_db, os.path.join(corpus_dir, f"{name}.db"), ids, n_notes)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Extract Baroque contemporaries from all.db.")
    parser.add_argument("all_db", help="path to all.db (lives outside serenda)")
    parser.add_argument("--corpus", default=_CORPUS, help="output corpus dir (default: <repo>/corpus)")
    parser.add_argument("--notes", type=int, default=None,
                        help="opening notes per piece; omit for full pieces (default: full)")
    args = parser.parse_args()
    build_baroque(args.all_db, args.corpus, args.notes)
