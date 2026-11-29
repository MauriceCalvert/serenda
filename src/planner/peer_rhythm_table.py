"""The mined peer-rhythm artefact, loaded and checked (peer_rhythm_grammar.md).

`data/mined/_corpus/peer_rhythm.yaml` -- produced by `tools/research/mine_peer_rhythm.py` over every
two-actuator movement of canonical.db, and read from that STAGED location until an ear-audition
promotes it into `data/grammars/device_schedule/` (the `quality_source` precedent). Two
products the drawn peer needs, and a third measured beside them:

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
  * `currency_profiles` -- the same rates split by the FIGURE's currency (peer_rhythm_grammar.md
    S6): WHERE Bach's peer attacks depends on what the figure runs in (against an 8th figure it
    keeps the beats, strikes the 8ths between less often than the pooled profile says -- 3/4: 0.21
    against 0.46 -- and the 16ths almost never).
    MEASURED AND NOT DRAWN FROM (operator ruling 2026-09-23, the split): the peer's rates stay the
    metre's until a held peer note is checked against the figure onsets it sounds through. Loaded
    and validated all the same -- external data is checked once, at load, or not trusted.

A (figure currency, metre) can be refused by operator ruling (`data/grammars/peer_rhythm_refusals.
yaml`, `peer_rhythm_refusals`): `serves` answers no for it, so the figure's draw never composes it.

External data, so every field is checked here and never again: a density outside (0, 1], a
profile whose rates leave [0, 1] or whose length disagrees with its metre, a population too
small to draw a colour from. The alternative is a silently-wrong grammar, the one failure mode
a generator cannot report on itself. A metre the planner asks for that the corpus never
profiled is a THROW, never a default (`profile`): composing an unmeasured metre would put
authored articulation into the piece under the appearance of a measurement.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import yaml

from axis_draw.axis_artefact import parse_corpus_stamp
from common.constants import HULL_MIN_POPULATION
from common.figure_currency import FIGURE_CURRENCIES
from planner.peer_rhythm_profiles import (
    MetreWeightProfile, _checked_currency_profiles, _checked_float, _checked_profiles,
)
from planner.peer_rhythm_refusals import PeerRefusal, load_peer_refusals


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
class PeerRhythmTable:
    """The whole artefact: the drawable density population + the shared metre profiles, pooled and
    split by the figure's currency."""

    densities: tuple[PeerDensityRow, ...]
    profiles: dict[str, MetreWeightProfile]
    currency_profiles: dict[str, dict[str, MetreWeightProfile]]
    refusals: tuple[PeerRefusal, ...]   # (figure currency, metre) pairs ruled out of the draw

    def density_values(self) -> tuple[float, ...]:
        """The population a piece draws its peer density from, ascending -- the `rng.choice`
        target, the `relief_schedule._MEASURED_RELIEF_PERCENT` role."""
        return tuple(sorted(row.density for row in self.densities))

    def rising_curves(self) -> tuple[tuple[tuple[float, ...], float], ...]:
        """The RISING sub-population as (normalised shape, the movement's own level): `rising_shapes`' shapes in
        their order, each with the median it was normalised by -- the level Bach sounds that shape at (the arch's
        floor, prelude_voices.md S14)."""
        return tuple(zip(self.rising_shapes(), self._rising_levels()))

    def _rising_levels(self) -> tuple[float, ...]:
        """Each rising movement's curve median, in `rising_shapes`' order."""
        return tuple(statistics.median(row.curve) for row in self.densities if self._rises(row))

    @staticmethod
    def _rises(row: "PeerDensityRow") -> bool:
        """The rising class's test (`rising_shapes`' docstring), one statement of it."""
        half: int = len(row.curve) // 2
        return (statistics.mean(row.curve[half:]) > statistics.mean(row.curve[:half]) and row.curve[-1] > row.curve[0]
                and statistics.median(row.curve) > 0)

    def rising_shapes(self) -> tuple[tuple[float, ...], ...]:
        """The RISING sub-population's curves as normalised shapes -- each divided by its own
        median, so it is a pure multiplier averaging ~1 and carries trajectory without level.

        Rising means BOTH that the second half's mean exceeds the first half's AND that the last
        bin exceeds the first: the movement lifts late and is still lifted when it ends. Two
        DIRECTION comparisons, deliberately not tuned cutoffs -- any threshold ("ends 15%
        busier") would be an authored musical number deciding which of Bach's pieces the engine
        imitates, the defect class the whole peer grammar exists to remove.

        The second clause is not redundant, and its absence was a measured fault (2026-08-15).
        The half-mean test alone admits a mid-piece BUMP that ends where it started: seed 1000
        drew `[1.0, 1.0, 1.0, 0.8, 0.73, 0.8, 1.67, 1.0]`, whose halves rise but whose
        first-to-last ratio is exactly 1.00 -- no lift at all where the piece needs one. What
        848 and 850 actually state is a lift that SUSTAINS to the close (848 holds 2.25x across
        its last three bins), which is what the two clauses together say.

        Pinning this class rather than drawing across the whole population is an operator ruling
        (2026-08-15) on the measured mixture: 37% of the corpus is flat, 17% falls, and a motion
        prelude that comes out falling is not the genre. The class is the drawable thing; its
        average is not (averaging the four classes yields an essentially flat mean shape).

        A movement whose curve has a zero median is dropped: it rests through more than half its
        bins, so it states no trajectory to normalise, and scaling by it would divide by zero."""
        out: list[tuple[float, ...]] = [
            tuple(c / statistics.median(row.curve) for c in row.curve) for row in self.densities if self._rises(row)]
        assert len(out) >= HULL_MIN_POPULATION, (
            f"only {len(out)} rising peer-density shape(s) in the population, below "
            f"HULL_MIN_POPULATION ({HULL_MIN_POPULATION}); a piece draws its density trajectory "
            f"from these, and a handful is not a population -- re-mine, never widen the class to "
            f"fill it")
        return tuple(out)

    def _refusal(self, *, metre: str, currency: str) -> "PeerRefusal | None":
        """The ruling that refuses a figure running in `currency` in `metre`, if one does."""
        assert currency in FIGURE_CURRENCIES, (
            f"{currency!r} is not a figure currency {FIGURE_CURRENCIES}; class the figure with "
            f"common.figure_currency.cell_currency, never by hand")
        return next((r for r in self.refusals if (r.currency, r.metre) == (currency, metre)), None)

    def serves(self, *, metre: str, currency: str) -> bool:
        """Whether no operator ruling refuses a dialogue figure running in `currency` in `metre` -- the
        question a figure's draw asks before it lets a dialogue piece run in that currency. It answers
        the ruling ONLY: a metre the corpus never profiled is `profile`'s throw, with its own reason,
        and the metre palette never draws one (`peer_rhythm_source.profiled_metres`)."""
        return self._refusal(metre=metre, currency=currency) is None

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

    def currency_profile(self, *, metre: str, currency: str) -> MetreWeightProfile:
        """The weight profile for one metre against a figure running in *currency* (peer_rhythm_grammar.md S6,
        ruling 2's keying, built by stage M1w). A missing pair is a THROW (L021), as `profile`'s."""
        by_metre = self.currency_profiles.get(currency, {})
        assert metre in by_metre, (
            f"no mined peer-rhythm profile for a {currency} figure in {metre!r} (profiled: "
            f"{sorted(by_metre)}): the refusal gate (serves_figure) should have stopped this figure, or the "
            f"artefact predates the currency split -- re-mine, never substitute the pooled profile")
        return by_metre[metre]


def _checked_curve(*, raw: object, source: str, where: str) -> tuple[float, ...]:
    """One movement's position curve: a non-empty list of ratios in [0, 1].

    Checked here and never again, like every other field. A MISSING curve is a hard throw and
    not an optional field: the artefact and this loader are re-mined together, so `curve: null`
    means the file predates the mine that writes it, and reading such a file as "no shape" would
    hand the planner a stationary population while claiming it measured trajectories."""
    assert isinstance(raw, list) and raw, (
        f"{source}: {where} curve must be a non-empty list, got {raw!r}. A row without one was "
        f"written by a mine older than the curve -- re-run tools/research/mine_peer_rhythm.py")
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


def load_peer_rhythm_table(*, path: Path, refusals: Path) -> PeerRhythmTable:
    """Read and fully validate the artefact and the ruled refusals against it. Throws on anything
    it cannot trust."""
    assert path.is_file(), (
        f"peer-rhythm artefact not found: {path}. Mine it with "
        f"`python tools/research/mine_peer_rhythm.py` -- there is no built-in table to fall back to, "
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
    table = PeerRhythmTable(
        densities=_checked_densities(raw=raw.get("density_population"), source=source),
        profiles=_checked_profiles(raw=raw.get("metre_profiles"), source=source),
        currency_profiles=_checked_currency_profiles(
            raw=raw.get("currency_profiles"), source=source),
        refusals=())
    return replace(table, refusals=load_peer_refusals(
        path=refusals, profiled=lambda metre: metre in table.profiles))
