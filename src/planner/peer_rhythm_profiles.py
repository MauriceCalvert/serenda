"""The mined peer artefact's per-metre WEIGHT PROFILES (pooled, and per figure currency), and the
shared field checker.

A sibling of `peer_rhythm_table` for the M008 size cap, and a cohesive one: the profile
record, the slot-count derivation that says how long it must be, and the check that refuses a
profile disagreeing with the metre it is filed under are one concern. `_checked_float`, the
numeric-field primitive both halves of the artefact validate through, lives here too so the
dependency runs one way. The table imports these;
nothing imports back (one-way, no cycle).

See `peer_rhythm_table` for the artefact as a whole and peer_rhythm_grammar.md for the grammar.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.figure_currency import FIGURE_CURRENCIES

# The articulation grid the profiles are read on (must match extract_peer_rhythm._SLOT): a
# metre's slot count is its bar length in 16ths, so the loader can recompute it and refuse a
# profile whose declared length disagrees with the metre it is filed under.
_SLOT: Fraction = Fraction(1, 16)


def _checked_float(*, raw: object, source: str, where: str,
                   lo: float, hi: float, inclusive_lo: bool) -> float:
    """One numeric field, in [lo, hi] (or (lo, hi] when `inclusive_lo` is False)."""
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool), (
        f"{source}: {where} must be numeric, got {raw!r}")
    value = float(raw)
    low_ok = value >= lo if inclusive_lo else value > lo
    assert low_ok and value <= hi, (
        f"{source}: {where} is {value}, outside "
        f"{'[' if inclusive_lo else '('}{lo}, {hi}]")
    return value


@dataclass(frozen=True)
class MetreWeightProfile:
    """One metre's pooled peer articulation: the attack rate of each bar-relative 16th slot."""

    metre: str
    slots: int
    bars: int
    rates: tuple[float, ...]   # len == slots, each in [0, 1]


def _slots_of(*, metre: str, source: str) -> int:
    """A metre's bar length in 16th slots, recomputed from the signature so a declared slot
    count can be checked against it. `'num/den'` -> `16 * num / den`, which must be integral."""
    parts = metre.split("/")
    assert len(parts) == 2 and all(p.isdigit() for p in parts), (
        f"{source}: metre key {metre!r} is not 'num/den'")
    num, den = int(parts[0]), int(parts[1])
    span = Fraction(num, den) / _SLOT
    assert span.denominator == 1, (
        f"{source}: metre {metre!r} is not expressible on the 16th grid (bar spans {span} "
        f"sixteenths); it should never have been profiled")
    return int(span)


def _checked_profiles(*, raw: object, source: str) -> dict[str, MetreWeightProfile]:
    """The metre profiles: per metre, a rate vector whose length is the metre's slot count."""
    assert isinstance(raw, dict) and raw, (
        f"{source}: `metre_profiles` must be a non-empty mapping")
    out: dict[str, MetreWeightProfile] = {}
    for metre, body in raw.items():
        metre = str(metre)
        assert isinstance(body, dict), (
            f"{source}: profile {metre!r} must be a mapping, got {type(body).__name__}")
        expected_slots = _slots_of(metre=metre, source=source)
        slots = body.get("slots")
        assert slots == expected_slots, (
            f"{source}: profile {metre!r} declares {slots} slots but the metre spans "
            f"{expected_slots} sixteenths")
        bars = body.get("bars")
        assert isinstance(bars, int) and not isinstance(bars, bool) and bars >= 1, (
            f"{source}: profile {metre!r} bars must be a positive integer, got {bars!r}")
        rates_raw = body.get("rates")
        assert isinstance(rates_raw, list) and len(rates_raw) == expected_slots, (
            f"{source}: profile {metre!r} rates must be a list of {expected_slots} values, "
            f"got {rates_raw!r}")
        rates = tuple(
            _checked_float(raw=r, source=source, where=f"profile {metre!r} slot {i}",
                           lo=0.0, hi=1.0, inclusive_lo=True)
            for i, r in enumerate(rates_raw))
        out[metre] = MetreWeightProfile(
            metre=metre, slots=expected_slots, bars=bars, rates=rates)
    return out


def _checked_currency_profiles(
    *, raw: object, source: str,
) -> dict[str, dict[str, MetreWeightProfile]]:
    """The per-CURRENCY profiles: for each figure currency, the metre profiles Bach's peer states
    against a figure running in it (peer_rhythm_grammar.md S6). Each inner mapping is checked exactly
    as `metre_profiles` is. A MISSING section is a throw, not an empty table: the artefact and this
    loader are re-mined together, so its absence means the file predates the currency split. The
    section is read by no draw (the split ruling, peer_rhythm_grammar.md S6), but a partial artefact
    is refused rather than half-trusted."""
    assert isinstance(raw, dict) and raw, (
        f"{source}: `currency_profiles` must be a non-empty mapping of figure currency -> metre "
        f"profiles, got {raw!r}. A file without it predates the currency-keyed mine -- re-run "
        f"tools/research/mine_peer_rhythm.py")
    out: dict[str, dict[str, MetreWeightProfile]] = {}
    for currency, body in raw.items():
        assert currency in FIGURE_CURRENCIES, (
            f"{source}: currency_profiles key {currency!r} is not a figure currency "
            f"{FIGURE_CURRENCIES} (common.figure_currency); the mine classes a bar's figure by that "
            f"rule alone, so another key means the file was written by a different mine")
        out[str(currency)] = _checked_profiles(raw=body, source=f"{source} [{currency}]")
    return out
