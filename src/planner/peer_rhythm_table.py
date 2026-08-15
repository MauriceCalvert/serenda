"""The mined peer-rhythm artefact, loaded and checked (peer_rhythm_grammar.md).

`data/mined/_corpus/peer_rhythm.yaml` -- produced by `tools/mine_peer_rhythm.py` over every
two-actuator movement of canonical.db, and read from that STAGED location until an ear-audition
promotes it into `data/grammars/device_schedule/` (the `quality_source` precedent). Two
products, because the drawn peer needs two different things:

  * `density_population` -- one median peer:figure onset ratio per movement, plus that ratio's
    per-position CURVE. The planner draws a piece's peer density from this POPULATION on its own
    salt, never the pooled mean: a scalar hands every piece the corpus average and no individual
    prelude, the failure the `relief_schedule` and `chord_quality` artefacts both carry a
    population to avoid (#0293). The curve is the same measurement's SHAPE, which the median
    discards -- and a shape is what a late density lift is made of. Measured across the 262
    movements: 37% flat, 29% rising, 17% falling, 16% arch, mean shape essentially flat. So the
    population has NO common trajectory and a consumer must NOT draw one from it blind; the
    classes are the drawable thing, not their average.
  * `metre_profiles` -- per metre, the pooled peer attack RATE of each bar-relative 16th slot.
    The planner shapes the per-bar peer onset schedule from these metrical weights.

External data, so every field is checked here and never again: a density outside (0, 1], a
profile whose rates leave [0, 1] or whose length disagrees with its metre, a population too
small to draw a colour from. The alternative is a silently-wrong grammar, the one failure mode
a generator cannot report on itself. A metre the planner asks for that the corpus never
profiled is a THROW, never a default (`profile`): composing an unmeasured metre would put
authored articulation into the piece under the appearance of a measurement.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from axis_draw.axis_artefact import parse_corpus_stamp
from common.constants import HULL_MIN_POPULATION

# The articulation grid the profiles are read on (must match extract_peer_rhythm._SLOT): a
# metre's slot count is its bar length in 16ths, so the loader can recompute it and refuse a
# profile whose declared length disagrees with the metre it is filed under.
_SLOT: Fraction = Fraction(1, 16)


@dataclass(frozen=True)
class PeerDensityRow:
    """One movement's peer-density draw value, with the provenance that makes it citable."""

    catalog_number: str
    ordinal: int
    metre: str
    bars: int
    density: float       # median peer:figure onset ratio over the movement's two-voice bars
    equal_rate: float    # share of those bars carrying equal onset counts
    # The same ratio per equal position bin, in bar order and in the same units -- `density`'s
    # shape rather than its midpoint. A bin may legitimately be 0.0 (the peer rests through it),
    # which is why this is checked on [0, 1] where `density`, a median that must exist, is (0, 1].
    curve: tuple[float, ...]


@dataclass(frozen=True)
class MetreWeightProfile:
    """One metre's pooled peer articulation: the attack rate of each bar-relative 16th slot."""

    metre: str
    slots: int
    bars: int
    rates: tuple[float, ...]   # len == slots, each in [0, 1]


@dataclass(frozen=True)
class PeerRhythmTable:
    """The whole artefact: the drawable density population + the shared metre profiles."""

    densities: tuple[PeerDensityRow, ...]
    profiles: dict[str, MetreWeightProfile]

    def density_values(self) -> tuple[float, ...]:
        """The population a piece draws its peer density from, ascending -- the `rng.choice`
        target, the `relief_schedule._MEASURED_RELIEF_PERCENT` role."""
        return tuple(sorted(row.density for row in self.densities))

    def profile(self, *, metre: str) -> MetreWeightProfile:
        """The pooled weight profile for one metre.

        A missing metre is a THROW, never a default (L021): it means the planner is composing
        a metre the corpus never states in enough two-voice bars, and inventing an
        articulation for it would put unmeasured rhythm into the piece under the appearance of
        a measurement."""
        assert metre in self.profiles, (
            f"no mined peer-rhythm profile for metre {metre!r}; the corpus profiles "
            f"{sorted(self.profiles)}. A metre without a profile is not one this corpus plays "
            f"in two voices often enough to measure -- fix the caller or re-mine, never "
            f"substitute a default")
        return self.profiles[metre]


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


def _checked_curve(*, raw: object, source: str, where: str) -> tuple[float, ...]:
    """One movement's position curve: a non-empty list of ratios in [0, 1].

    Checked here and never again, like every other field. A MISSING curve is a hard throw and
    not an optional field: the artefact and this loader are re-mined together, so `curve: null`
    means the file predates the mine that writes it, and reading such a file as "no shape" would
    hand the planner a stationary population while claiming it measured trajectories."""
    assert isinstance(raw, list) and raw, (
        f"{source}: {where} curve must be a non-empty list, got {raw!r}. A row without one was "
        f"written by a mine older than the curve -- re-run tools/mine_peer_rhythm.py")
    return tuple(
        _checked_float(raw=v, source=source, where=f"{where} curve[{i}]",
                       lo=0.0, hi=1.0, inclusive_lo=True)
        for i, v in enumerate(raw))


def _checked_densities(*, raw: object, source: str) -> tuple[PeerDensityRow, ...]:
    """The density population: one row per movement, each a valid onset ratio in (0, 1]."""
    assert isinstance(raw, list) and raw, (
        f"{source}: `density_population` must be a non-empty list")
    out: list[PeerDensityRow] = []
    for row in raw:
        assert isinstance(row, dict), (
            f"{source}: a density row must be a mapping, got {type(row).__name__}")
        where = f"density row {row.get('catalog_number')!r}/{row.get('ordinal')}"
        bars = row.get("bars")
        assert isinstance(bars, int) and not isinstance(bars, bool) and bars >= 1, (
            f"{source}: {where} bars must be a positive integer, got {bars!r}")
        out.append(PeerDensityRow(
            catalog_number=str(row.get("catalog_number")),
            ordinal=int(row["ordinal"]),
            metre=str(row.get("metre")),
            bars=bars,
            density=_checked_float(
                raw=row.get("density"), source=source, where=f"{where} density",
                lo=0.0, hi=1.0, inclusive_lo=False),
            equal_rate=_checked_float(
                raw=row.get("equal_rate"), source=source, where=f"{where} equal_rate",
                lo=0.0, hi=1.0, inclusive_lo=True),
            curve=_checked_curve(raw=row.get("curve"), source=source, where=where)))
    widths: set[int] = {len(r.curve) for r in out}
    assert len(widths) == 1, (
        f"{source}: density rows disagree on curve width {sorted(widths)}; every movement's "
        f"curve is binned to the same resolution, so a mixture means the artefact was written "
        f"by two different mines -- re-mine, never reconcile by truncating")
    assert len(out) >= HULL_MIN_POPULATION, (
        f"{source}: {len(out)} density row(s), below HULL_MIN_POPULATION "
        f"({HULL_MIN_POPULATION}); a piece draws its peer density from this population, and a "
        f"handful is not one")
    assert len({r.catalog_number for r in out}) >= 2, (
        f"{source}: every density row is from catalogue {out[0].catalog_number!r}; a peer "
        f"grammar drawn from one work's movements is not the shared two-voice texture")
    return tuple(out)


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


def load_peer_rhythm_table(*, path: Path) -> PeerRhythmTable:
    """Read and fully validate the artefact. Throws on anything it cannot trust."""
    assert path.is_file(), (
        f"peer-rhythm artefact not found: {path}. Mine it with "
        f"`python tools/mine_peer_rhythm.py` -- there is no built-in table to fall back to, "
        f"because an authored peer rhythm is exactly what the 2026-08-14 ruling forbids")
    source: str = str(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict), (
        f"{source}: the artefact must be a YAML mapping, got {type(raw).__name__}")
    meta = raw.get("meta")
    assert isinstance(meta, dict), (
        f"{source}: `meta` must be a mapping carrying the corpus stamp")
    # A009: the PLANNER-side stamp reader, the same one quality_table / genre_length use.
    parse_corpus_stamp(raw=meta.get("corpus"), source=source)
    return PeerRhythmTable(
        densities=_checked_densities(raw=raw.get("density_population"), source=source),
        profiles=_checked_profiles(raw=raw.get("metre_profiles"), source=source))
