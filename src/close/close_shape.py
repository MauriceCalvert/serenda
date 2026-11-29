"""The corpus-wide close: how long it is, and what sounds over the dominant bass (S5.3).

**NOT a slice measurement, and that is what keeps steps 2 and 3 independent of step 4.**
The close-length measurement is corpus-wide, over **433 movements** selected by the extent
rule authored in `planner_authority_measurements.md` S2 (#0283, 2026-08-06).

**The 752-movement population this module was first written against is RETIRED**: no
selection criterion was ever recorded for it, so it was not reproducible, and every figure
derived from it is dead. Chiefly: the median is **1**, not 2, and the single-bar close is
the COMMON case at 62% rather than a 42% minority -- so a one-bar departure is the ordinary
path through S5.2's template invariant, not its edge.

**Nothing predicts the length -- but by less than the retired figures claimed.** Re-based on
433: total bars rho -0.044 (p 0.365), key areas +0.008 (p 0.86), density -0.100 (p 0.039),
note count -0.107 (p 0.026). Density and note count are nominally significant at 0.05 and
both exceed |rho| 0.10; four tests were run, so the threshold is Bonferroni's 0.0125 and
neither survives it. That is what keeps the claim standing, and it is the honest way to
state it -- never as a flat "nothing predicts it".

**Reserving a percentage of the piece for the close is wrong because the length is
INDEPENDENT of the piece's length** (rho -0.044, p 0.365): a proportional reserve would
scale something that does not scale. It is NOT wrong because close-as-share correlates
negatively with total bars. That figure -- -0.658 on the retired population, -0.859
re-based -- is an ARTEFACT and must never be cited: `share = close / bars` regressed on
`bars` carries the divisor on both sides, so it is forced negative whether or not any
relationship exists. A 200-resample i.i.d. shuffle null puts the observed -0.859 INSIDE its
own null (median -0.846, 2.5/97.5 = -0.864/-0.826). It is the independence above restated
in a form that merely looks like separate evidence.

`parse_close_shape` asserts the mined CDF reproduces every published statistic of the 433
population -- the file's own falsifiability gate, held in `close_statistics`. This is what
stops a re-mine against a different population from silently changing the close, and it is
what caught the retired population's own irreproducibility.
"""
from dataclasses import dataclass
from pathlib import Path

import yaml

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from close.close_statistics import assert_close_statistics
from common.constants import CLOSE_INTERVALS, RATE_SUM_TOLERANCE

CLOSE_SHAPE_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "close_shape.yaml"
)
_TOP_KEYS: frozenset[str] = frozenset({
    "population", "corpus", "length_cdf", "dominant_upper",
})
_CACHE: dict[str, "CloseShape"] = {}


@dataclass(frozen=True)
class CloseShape:
    """The corpus-wide close: how long it is, and what sounds over the dominant bass."""

    population:     int                              # 433; asserted by close_statistics
    corpus:         CorpusStampFields
    length_cdf:     tuple[tuple[int, float], ...]    # (bars, cumulative), ascending, last 1
    dominant_upper: tuple[tuple[str, float], ...]    # (interval name, mass), sums to 1


def _cdf(*, raw: object, source: str) -> tuple[tuple[int, float], ...]:
    """The (bars, cumulative) pairs, asserted ascending in both and reaching exactly 1."""
    assert isinstance(raw, list) and raw, f"{source}: length_cdf must be a non-empty list"
    out: list[tuple[int, float]] = []
    for entry in raw:
        assert isinstance(entry, list) and len(entry) == 2, (
            f"{source}: each length_cdf row must be [bars, cumulative], got {entry!r}")
        out.append((int(entry[0]), float(entry[1])))
    for (prev_bars, prev_mass), (bars, mass) in zip(out, out[1:]):
        assert bars > prev_bars, f"{source}: length_cdf is not ascending in bars at {bars}"
        assert mass >= prev_mass, (
            f"{source}: length_cdf cumulative mass falls at {bars}: {prev_mass} -> {mass}")
    assert abs(out[-1][1] - 1.0) < 1e-6, (
        f"{source}: length_cdf's last cumulative is {out[-1][1]}, not 1")
    return tuple(out)


def _intervals(*, raw: object, source: str) -> tuple[tuple[str, float], ...]:
    """The dominant-upper distribution: every name attested, the masses summing to 1."""
    assert isinstance(raw, list) and raw, f"{source}: dominant_upper must be a non-empty list"
    out: list[tuple[str, float]] = []
    for entry in raw:
        assert isinstance(entry, list) and len(entry) == 2, (
            f"{source}: each dominant_upper row must be [interval, mass], got {entry!r}")
        name = str(entry[0])
        assert name in CLOSE_INTERVALS, (
            f"{source}: dominant_upper names {name!r}, not in {sorted(CLOSE_INTERVALS)}")
        out.append((name, float(entry[1])))
    names = [n for n, _m in out]
    assert len(set(names)) == len(names), f"{source}: dominant_upper repeats a name: {names}"
    total = sum(m for _n, m in out)
    assert abs(total - 1.0) < RATE_SUM_TOLERANCE * len(out) + 1e-6, (
        f"{source}: dominant_upper masses sum to {total}, not 1; an unnamed remainder is "
        f"an interval the draw cannot emit, and a fallback interval would be an L021 fallback")
    return tuple(out)


def parse_close_shape(*, data: object, source: str) -> CloseShape:
    """Pure parse+validate of a loaded close-shape mapping (no filesystem)."""
    assert isinstance(data, dict), f"{source}: close shape must be a mapping"
    assert set(data) == _TOP_KEYS, (
        f"{source}: unknown or missing span(s) {sorted(set(data) ^ _TOP_KEYS)}; legal set "
        f"is exactly {sorted(_TOP_KEYS)}")
    cdf = _cdf(raw=data["length_cdf"], source=source)
    population = int(data["population"])
    assert_close_statistics(cdf=cdf, population=population, source=source)
    return CloseShape(population=population,
                      corpus=parse_corpus_stamp(raw=data["corpus"], source=source),
                      length_cdf=cdf,
                      dominant_upper=_intervals(raw=data["dominant_upper"], source=source))


def load_close_shape(*, path: Path = CLOSE_SHAPE_PATH) -> CloseShape:
    """Load the corpus-wide close shape. Cached one entry per path per process."""
    key: str = str(path)
    if key in _CACHE:
        return _CACHE[key]
    assert path.is_file(), (
        f"close shape not found: {path}. Regenerate with "
        f"`python tools/research/mine_close_shape.py`")
    _CACHE[key] = parse_close_shape(data=yaml.safe_load(path.read_text(encoding="utf-8")),
                                    source=str(path))
    return _CACHE[key]
