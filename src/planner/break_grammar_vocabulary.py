"""Loader for the mined prelude BREAK GRAMMAR -- the per-piece alphabet the break plan draws from.

Reads `data/mined/<slice>/break_grammar.yaml` (tools/research/mine_prelude_break.py, prelude_break_plan.md
S5.2) into validated per-piece MEMBERS: each source prelude's form events (kind + the crest window,
as bars and as a fraction of that piece's span). The plan draws a MEMBER's whole event set, never
the pooled kind rates -- a pooled mean is a piece nobody wrote, and the mine records that the
events co-occur (swell with migration, seam alone). Defensive: external YAML is assumed faulty,
every field is checked and an untrusted value throws naming the fix (the journey loader's idiom).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

# The mine's event alphabet (analysis/form/break_events.py EVENT_KINDS). A kind outside it is a
# schema drift between the mine and this reader, refused rather than folded.
EVENT_KINDS: frozenset[str] = frozenset({"swell", "migration", "loosening", "seam", "staircase"})


@dataclass(frozen=True)
class MemberEvent:
    kind: str
    lo: int             # the crest window's bars in the source piece (1-based, inclusive)
    hi: int
    fraction: float     # the window's centre bar over the source's span, in [0, 1]


@dataclass(frozen=True)
class BreakMember:
    work: str                          # "BWV 860"
    bars: int
    contract: str                      # the mine's two-voice contract bin
    events: tuple[MemberEvent, ...]    # empty: a FLAT piece


@dataclass(frozen=True)
class BreakGrammar:
    members: tuple[BreakMember, ...]   # every classified member, flat ones included


def load_break_grammar(path: Path) -> BreakGrammar:
    """Parse and validate the mined grammar. A `too_short` member (unclassified) is left out."""
    assert path.exists(), (
        f"break grammar not found: {path} -- run tools/research/mine_prelude_break.py --db <canonical.db> "
        f"--slice <slice>")
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and isinstance(data.get("preludes"), dict) and data["preludes"], (
        f"{path}: top level must carry a non-empty `preludes:` mapping")
    members = tuple(
        _member(work=str(work), row=row, path=path)
        for work, row in data["preludes"].items() if _classified(row))
    assert members and any(m.events for m in members), (
        f"{path}: no classified member carries an event -- the alphabet is empty")
    return BreakGrammar(members=members)


def _classified(row: object) -> bool:
    return isinstance(row, dict) and isinstance(row.get("events"), list)


def _member(*, work: str, row: dict, path: Path) -> BreakMember:
    bars: object = row.get("bars")
    assert isinstance(bars, int) and bars > 0, f"{path}: {work} carries no positive `bars`"
    contract: object = row.get("contract")
    assert isinstance(contract, str) and contract, f"{path}: {work} carries no `contract`"
    events: list[MemberEvent] = []
    for raw in row["events"]:
        assert isinstance(raw, dict) and raw.get("kind") in EVENT_KINDS, (
            f"{path}: {work} event {raw!r} names no kind in {sorted(EVENT_KINDS)}")
        span: object = raw.get("bars")
        assert isinstance(span, list) and len(span) == 2 and 1 <= int(span[0]) <= int(span[1]) <= bars, (
            f"{path}: {work} event {raw['kind']} has bars {span!r}, not a window inside 1..{bars}")
        lo, hi = int(span[0]), int(span[1])
        events.append(MemberEvent(kind=str(raw["kind"]), lo=lo, hi=hi,
                                  fraction=((lo + hi) / 2) / bars))  # lawcheck: L028 a bar over the piece's bars -- the mine's own position measure
    return BreakMember(work=work, bars=int(bars), contract=str(contract), events=tuple(events))
