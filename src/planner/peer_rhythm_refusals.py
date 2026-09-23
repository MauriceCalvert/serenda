"""The (figure currency, metre) pairs refused by operator ruling
(`data/grammars/peer_rhythm_refusals.yaml`).

A dialogue piece may run its figure in any currency in a profiled metre unless a ruling here
refuses the pair (peer_rhythm_grammar.md S6). A sibling of `peer_rhythm_table` for the M008 cap: the
table asks it which pairs are refused, and nothing imports back.

External data, so every field is checked, and one check is against the artefact itself: an entry
must name a metre the peer is drawn in. A refusal in a metre the mine no longer profiles refuses
what the metre palette already never composes -- a ruling nobody is enforcing any more -- and a stale
ruling fails loudly rather than lingering.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Callable

import yaml

from common.figure_currency import FIGURE_CURRENCIES


@dataclass(frozen=True)
class PeerRefusal:
    """One ruled refusal: a dialogue figure running in `currency` in `metre` is never composed."""

    currency: str
    metre: str
    ruled: str       # the ruling's date, ISO
    reason: str      # the measurement the ruling rests on, stated in full


def load_peer_refusals(
    *, path: Path, profiled: Callable[[str], bool],
) -> tuple[PeerRefusal, ...]:
    """Read and validate the refusals; `profiled(metre)` says whether the mined table profiles the
    metre the peer would be drawn in. Throws on anything it cannot trust."""
    assert path.is_file(), (
        f"peer-rhythm refusals not found: {path}. It is authored, not mined: the operator's rulings "
        f"on which (figure currency, metre) a dialogue piece may never compose "
        f"(peer_rhythm_grammar.md S6)")
    # The keys one refusal must carry, exactly: what is refused, when it was ruled, and why.
    keys: frozenset[str] = frozenset({"currency", "metre", "ruled", "reason"})
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and set(raw) == {"refusals"} and isinstance(raw["refusals"], list), (
        f"{path}: must be a mapping holding exactly one key, `refusals`, a list")
    out: list[PeerRefusal] = []
    for entry in raw["refusals"]:
        assert isinstance(entry, dict) and set(entry) == keys, (
            f"{path}: a refusal must carry exactly {sorted(keys)}, got {entry!r}")
        assert all(isinstance(entry[k], str) and entry[k].strip() for k in keys), (
            f"{path}: every field of refusal {entry!r} must be a non-blank quoted string -- a null or "
            f"a bare YAML date would otherwise load as text nobody wrote")
        refusal = PeerRefusal(**{k: entry[k] for k in sorted(keys)})
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", refusal.ruled), (
            f"{path}: refusal ruled {refusal.ruled!r} is not an ISO date (YYYY-MM-DD)")
        date.fromisoformat(refusal.ruled)   # a well-formed but impossible date throws, naming it
        assert refusal.currency in FIGURE_CURRENCIES, (
            f"{path}: refusal {entry!r} needs a figure currency {FIGURE_CURRENCIES}")
        assert profiled(refusal.metre), (
            f"{path}: refuses a {refusal.currency} figure in {refusal.metre}, a metre the mined table "
            f"does not profile, so no dialogue piece is composed in it -- the ruling is stale. Delete "
            f"the entry (the metre palette refuses it on its own) or re-rule against the current mine")
        assert (refusal.currency, refusal.metre) not in {(r.currency, r.metre) for r in out}, (
            f"{path}: refuses {refusal.currency} in {refusal.metre} twice")
        out.append(refusal)
    return tuple(out)
