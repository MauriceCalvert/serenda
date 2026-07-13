"""Sigma -- the finite tonal type of a sentence (doc SS2.5, build step 3).

Sigma is a finite symbolic record threaded through the sentence, one verb at a
time, BEFORE a single note exists. Its bounded slot sets keep the type-check a
decidable finite automaton: ``region`` ranges over ~10 named tonal slots (the
count bounds how chromatic a form may be -- overflow is a located hard error, no
fallback, doc SS8 open decision 1); ``referents`` over a bounded founded-id set;
the flags (``dominant_locked``, ``pedal``, ``terminal_owed``) gate the frame
verbs. ``voices`` carries the resolved voice ceiling so ANSWER can require >= 2.
Frozen (L022); every transition returns a fresh Sigma via ``replace``.
"""
from dataclasses import dataclass
from enum import Enum, auto


class Region(Enum):
    home = auto()
    dominant = auto()
    subdominant = auto()
    relative = auto()
    mediant = auto()
    away1 = auto()
    away2 = auto()
    dominant_of_home = auto()
    foreign_a = auto()
    foreign_b = auto()


class Forces(Enum):
    tutti = auto()
    solo = auto()


class Currency(Enum):
    low = auto()
    mid = auto()
    high = auto()


@dataclass(frozen=True)
class Sigma:
    region: Region
    referents: frozenset[str]
    dominant_locked: bool
    pedal: bool
    terminal_owed: bool
    carrier: "str | None"
    forces: Forces
    currency: Currency
    panel_depth: int
    contrast_count: int
    voices: int


def sigma0(*, voices: int = 2) -> Sigma:
    """The initial type: at home, nothing founded, a terminal close owed (SS4 Accept)."""
    return Sigma(
        region=Region.home, referents=frozenset(), dominant_locked=False,
        pedal=False, terminal_owed=True, carrier=None, forces=Forces.tutti,
        currency=Currency.mid, panel_depth=0, contrast_count=0, voices=voices,
    )
