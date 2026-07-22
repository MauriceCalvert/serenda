"""Parse ``docs/Tier6_Reference/bach_catalogue.md`` -> BWV -> authoritative key + meter
cross-check (spec S3).

The catalogue is a set of GitHub-markdown tables sharing the header
``| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | ...``. A BWV
integer can appear on several rows (a ``work`` row plus ``movement`` sub-rows and
letter/dot variants such as ``846a`` / ``849.2`` that fold to the same integer via
DB-id matching -- spec S3). For identity we want the canonical *work* row: preferred
is the row whose BWV token is exactly the bare integer and whose kind is ``work``.

Key is canonicalised via ``keys.canonical_key`` (modal/ambiguous -> ``None`` = flag).
Meters are the ``;``-split Time-sig cell -- a *cross-check* on the note-derived meter,
never the movement-count oracle (that gap is why the operator ruled title-count).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from tools.bach_clean.keys import canonical_key

_INT_RE: re.Pattern[str] = re.compile(r"^(\d+)")
_HEADER_FIRST: str = "BWV"


@dataclass(frozen=True)
class CatEntry:
    bwv: int
    token: str          # raw BWV token, e.g. "846", "846a", "849/1"
    kind: str           # "work" | "movement" | "section"
    title: str          # catalogue Title cell (occasion fallback for title-less files)
    key: str | None     # canonical spelled key, or None if modal/ambiguous
    meters: tuple[str, ...]   # e.g. ("2/2", "6/4"); cross-check only


def _cells(line: str) -> list[str] | None:
    if not line.startswith("| "):
        return None
    parts = [p.strip() for p in line.strip().strip("|").split("|")]
    return parts if len(parts) >= 8 else None


def parse(md_path: str) -> dict[int, CatEntry]:
    """BWV integer -> canonical ``CatEntry`` (work row preferred). Deterministic."""
    best: dict[int, CatEntry] = {}
    with open(md_path, encoding="utf-8") as fh:
        for line in fh:
            cells = _cells(line)
            if cells is None or cells[0] == _HEADER_FIRST or cells[1] == "Kind":
                continue
            m = _INT_RE.match(cells[0])
            if m is None:
                continue
            bwv = int(m.group(1))
            meters = tuple(s.strip() for s in cells[6].split(";") if s.strip())
            entry = CatEntry(bwv=bwv, token=cells[0], kind=cells[1], title=cells[3],
                             key=canonical_key(cells[4]), meters=meters)
            if _prefer(entry, best.get(bwv)):
                best[bwv] = entry
    assert best, f"no catalogue rows parsed from {md_path!r} -- format changed?"
    return best


def _prefer(new: CatEntry, cur: CatEntry | None) -> bool:
    """Prefer a bare-integer ``work`` row over movements/variants; else keep first."""
    if cur is None:
        return True
    new_bare = new.token.isdigit() and new.kind == "work"
    cur_bare = cur.token.isdigit() and cur.kind == "work"
    return new_bare and not cur_bare
