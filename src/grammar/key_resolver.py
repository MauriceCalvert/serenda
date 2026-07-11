"""Key derivations for the ritornello Form's concerto tour.

The tour (bwv1054_grammar.md S6): home, dominant, relative minor, the
subdominant-side loop stations (IV, v, ii), and the mediant-minor far point.
Built on planner.key_planner's parse/naming primitives (A007) -- sharp-default
internal spelling throughout (L026). `resolve_key` is the program table's
symbol resolver (data/grammars/ritornello/program.yaml `key:` entries): a dict
registry (A001), one callable per symbol.
"""

from typing import Callable

from planner.key_planner import _name_for, dominant, relative
from theory.harmony import parse_key

# Semitone offsets from a major tonic to the tour stations.
_MEDIANT_ST: int = 4     # degree 3 -> the mediant minor (iii)
_DOMINANT_ST: int = 7    # degree 5 -> dominant major / minor
_SUBDOMINANT_ST: int = 5
_SUPERTONIC_ST: int = 2


def _major_station(home_key: str, offset_st: int, minor: bool) -> str:
    root_pc, mode = parse_key(key=home_key)
    assert mode == "major", (
        f"the ritornello tour is defined on major home keys; got {home_key!r} "
        f"(minor-mode concerto schema is out of v1 scope, bwv1054_genre.md S1)"
    )
    return _name_for(pc=root_pc + offset_st, minor=minor)


def mediant_minor(home_key: str) -> str:
    """The far-point key: the minor key on degree 3 (D -> F#m)."""
    return _major_station(home_key=home_key, offset_st=_MEDIANT_ST, minor=True)


def dominant_minor(home_key: str) -> str:
    """The minor key on degree 5 (D -> Am): the B5 loop's middle rung."""
    return _major_station(home_key=home_key, offset_st=_DOMINANT_ST, minor=True)


def subdominant_major(home_key: str) -> str:
    """The major key on degree 4 (D -> G): the B5 loop's first rung."""
    return _major_station(home_key=home_key, offset_st=_SUBDOMINANT_ST, minor=False)


def supertonic_minor_key(home_key: str) -> str:
    """The minor key on degree 2 (D -> Em): the B5 loop's close rung."""
    return _major_station(home_key=home_key, offset_st=_SUPERTONIC_ST, minor=True)


def _home(home_key: str) -> str:
    return home_key


_KEY_RESOLVERS: dict[str, Callable[[str], str]] = {
    "home": _home,
    "dominant": dominant,
    "subdominant": subdominant_major,
    "relative": relative,
    "mediant_minor": mediant_minor,
    "dominant_minor": dominant_minor,
    "supertonic_minor": supertonic_minor_key,
}


def key_symbols() -> frozenset[str]:
    """The legal program-table key symbols."""
    return frozenset(_KEY_RESOLVERS)


def resolve_key(*, symbol: str, home_key: str) -> str:
    fn: Callable[[str], str] | None = _KEY_RESOLVERS.get(symbol)
    assert fn is not None, (
        f"unknown key symbol {symbol!r}; known: {sorted(_KEY_RESOLVERS)} -- "
        f"fix the entry in data/grammars/ritornello/program.yaml"
    )
    return fn(home_key)
