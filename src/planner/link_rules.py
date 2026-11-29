"""The sequence LINK rules: how Bach's sequences restate, vary and break their units
(data/mined/manualiter_toccata/sequence_links.yaml, mined by tools/research/toccata_links.py; docs/Tier3_Design/toccata/
toccata_implement.md S4c items 2 and 5 -- item 9's reader, the capriccio's sequence body, was deleted 2026-10-09),
loaded and checked. A slice's links sit beside its mined ideas (`links_path`).

The file is MINED; nothing in it is typed by hand, and the composer reads only this, never a Bach piece (R10). A
fault names the regenerate command: external data is assumed faulty (CLAUDE.md, Coding).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from paired_ideas.paired_slices import slice_path

_LINKS_FILE: str = "sequence_links.yaml"
LINKS_PATH: Path = Path(__file__).resolve().parents[2] / "data" / "mined" / "manualiter_toccata" / _LINKS_FILE
_REGENERATE: str = (r"regenerate it: .venv\Scripts\python.exe tools\research\toccata_links.py --out "
                    r"data\mined\manualiter_toccata\sequence_links.yaml")
POSITIONS: tuple[str, ...] = ("2", "3", "4+")
EXACT: str = "exact"
VARIED: str = "varied"
EXCURSION: str = "resume"       # the miner's name: free unit(s), then the model resumes
BUILT_KINDS: tuple[str, ...] = (EXACT, VARIED, EXCURSION)


@dataclass(frozen=True)
class LinkRules:
    """Per link position ('2', '3', '4+'), the counts of the link kinds the composer builds (exact, varied,
    excursion); a varied link's strikes changed (1, 2, 3 = 3 or more); (varied links changing only the join, varied
    links); after a varied link, (its form kept, the old model restored); excursions by length in units; and the
    fugues holding a whole sequence that RETURNS later (returning, of)."""
    by_link: dict[str, dict[str, int]]
    strikes_changed: dict[int, int]
    join_only: tuple[int, int]
    after_varied: tuple[int, int]
    excursions: dict[int, int]
    returns: tuple[int, int]
    return_gap_bars: int            # a return starts at least this many bars after the sequence it restates ends
    exact_runs: dict[int, int]      # runs of consecutive exact links by length (6 = 6 or more)
    breaks: dict[str, int]          # what breaks a run of exact links, by kind ('end:...' = the chain ends)


def _counts(raw: dict, where: str) -> dict[int, int]:
    counts: dict[int, int] = {int(str(k).split()[-1]): int(v) for k, v in raw.items()}
    assert counts and all(v > 0 for v in counts.values()), f"{where}: empty or non-positive counts; {_REGENERATE}"
    return counts


def _pair(raw: list, where: str) -> tuple[int, int]:
    hits, of = (int(x) for x in raw)
    assert 0 <= hits <= of and of > 0, f"{where}: {raw} is not (hits, of) with 0 <= hits <= of; {_REGENERATE}"
    return hits, of


@lru_cache(maxsize=4)
def load_links(path: Path = LINKS_PATH) -> LinkRules:
    """The mined link rules, every section checked; a missing or malformed section is refused with the fix named."""
    assert path.is_file(), f"{path} not found; {_REGENERATE}"
    doc: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc.get("schema") == "toccata_sequence_links", f"{path}: not a toccata_sequence_links file; {_REGENERATE}"
    by_link: dict[str, dict[str, int]] = {
        p: {k: int(doc["by_link"][p].get(k, 0)) for k in BUILT_KINDS} for p in POSITIONS}
    assert all(sum(v.values()) > 0 for v in by_link.values()), f"{path}: a link position counts nothing; {_REGENERATE}"
    after: dict = doc["after_varied"]
    return LinkRules(by_link=by_link, strikes_changed=_counts(doc["strikes_changed"], "strikes_changed"),
                     join_only=_pair(doc["join_only"], "join_only"),
                     after_varied=_pair([after["kept"], after["kept"] + after["restored"]], "after_varied"),
                     excursions=_counts(doc["excursions"], "excursions"),
                     returns=_pair(doc["returns"], "returns"), return_gap_bars=int(doc["return_gap_bars"]),
                     exact_runs=_counts(doc["exact_runs"], "exact_runs"),
                     breaks={str(k): int(v) for k, v in doc["breaks"].items()})


def links_path(slice_name: str) -> Path:
    """The link rules of the slice a brief names: the mined file beside its ideas (`paired_slices.slice_path`)."""
    return slice_path(slice_name).parent / _LINKS_FILE


def position(link: int) -> str:
    """The rules' position key of the *link*-th link of a chain (2, 3, then '4+'); the first unit is no link."""
    assert link >= 2, f"link {link}: a chain's first link is its second unit (2)"
    return POSITIONS[min(link, 4) - 2]
