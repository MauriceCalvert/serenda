# Degree convention: 1-based. Duration convention: whole-note units.

"""Parse a canon block's `phrasing:` mapping into a `CanonPhrasing` (canon_engine.md section
11.14). Defensive: every value is external data, and a malformed block refuses with the key it
names. Absent yields None, which keeps the drawn span schedule.

    phrasing:
      phrase_bars: 6
      stable_degrees: [1, 3, 5]
      cadence_hold: 1/2
      entry_reach: 2
      register: {home: 0, away: 2, climax: 4}
"""

from fractions import Fraction

from common.domain_canon_phrasing import CanonPhrasing

_KEYS: frozenset[str] = frozenset(
    {"phrase_bars", "stable_degrees", "cadence_hold", "entry_reach", "register"})
_REGISTER_KEYS: frozenset[str] = frozenset({"home", "away", "climax"})


def _mapping(*, raw: object, field: str, keys: frozenset[str]) -> dict:
    """A sub-mapping carrying exactly `keys`; anything else refuses, naming the difference."""
    assert isinstance(raw, dict), f"canon {field} must be a mapping, got {raw!r}"
    assert set(raw) == keys, (
        f"canon {field} must carry exactly {sorted(keys)}; missing "
        f"{sorted(keys - set(raw))}, unknown {sorted(set(raw) - keys)}")
    return raw


def _int(*, raw: object, field: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool), (
        f"canon {field} must be an integer, got {raw!r}")
    return raw


def phrasing_from_block(raw: object) -> CanonPhrasing | None:
    """The phrase plan, or None when the block carries no `phrasing:` key."""
    if raw is None:
        return None
    block = _mapping(raw=raw, field="phrasing", keys=_KEYS)
    register = _mapping(raw=block["register"], field="phrasing.register", keys=_REGISTER_KEYS)
    hold: object = block["cadence_hold"]
    assert isinstance(hold, str) and "/" in hold, (
        f"canon phrasing.cadence_hold must be an 'a/b' fraction of the bar, got {hold!r}")
    degrees: object = block["stable_degrees"]
    assert isinstance(degrees, list), (
        f"canon phrasing.stable_degrees must be a list of degrees, got {degrees!r}")
    return CanonPhrasing(
        phrase_bars=_int(raw=block["phrase_bars"], field="phrasing.phrase_bars"),
        stable_degrees=tuple(_int(raw=d, field="phrasing.stable_degrees[]") for d in degrees),
        cadence_hold=Fraction(hold),
        entry_reach=_int(raw=block["entry_reach"], field="phrasing.entry_reach"),
        register_home=_int(raw=register["home"], field="phrasing.register.home"),
        register_away=_int(raw=register["away"], field="phrasing.register.away"),
        register_climax=_int(raw=register["climax"], field="phrasing.register.climax"))
