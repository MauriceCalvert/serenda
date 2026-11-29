"""Do the middle entries come in PAIRS in one key? Bach's nine toccata fugues, outer lines only
(docs/Tier3_Design/toccata/toccata_implement.md S4c item 7; toccata_keys.md S3 rule 10: 911 states two entries in each
key, 913/2 three in iv).

For every subject entry `toccata_keys._entries` finds past the exposition (the first V entries, V the fugue's voice
count, `toccata_countersubject._voices`), it is PAIRED when the next entry starts within a bar of its end at the same
transposition (the subject in the same key). `pairs` counts (paired, middle entries) per fugue and pooled, which
`tools/research/mine_toccata_ideas.py` writes as `entry_pairs`.

    .venv\\Scripts\\python.exe tools\\research\\toccata_entry_pairs.py [--db ...]
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from toccata_countersubject import _voices
from toccata_keys import _entries, _fugues, _read_lines
from toccata_t1_study import _DB

_WITHIN_BARS: int = 1           # the partner starts at most a bar after the entry ends


def pairs(db: sqlite3.Connection) -> dict[str, tuple[int, int]]:
    """Per fugue `bwv/ordinal`, (middle entries followed at once by an entry in the same key, middle entries)."""
    out: dict[str, tuple[int, int]] = {}
    for s in _fugues(db):
        lines = _read_lines(db, s)
        found = _entries(s, lines)
        middle = found[_voices(db, s, lines.ppq):]
        paired = sum(1 for e, f in zip(middle, middle[1:]) if f.trans == e.trans and f.bar <= e.end_bar + _WITHIN_BARS)
        out[f"{s.bwv}/{s.ordinal}"] = (paired, len(middle))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    found = pairs(db)
    for fugue, (paired, middle) in found.items():
        print(f"{fugue}: {paired} of {middle} middle entries paired in their key")
    print(f"pooled: {sum(p for p, _m in found.values())} of {sum(m for _p, m in found.values())}")


if __name__ == "__main__":
    main()
