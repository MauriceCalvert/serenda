"""The corpus-wide close: how long it is, and what sounds over the dominant bass (S5.3).

**NOT a slice measurement, and that is what keeps steps 2 and 3 independent of step 4.**
The close-length measurement is over 752 movements across 22 genres, genre barely moves it
(medians 1.0 to 3.0), and nothing predicts it -- total bars rho +0.047, key areas +0.007,
density +0.019, note count +0.043. It is not a proportion either: close-as-share against
total bars is rho = -0.658, p = 2.2e-94, so longer pieces close proportionally SHORTER.
That figure is the measured kill on reserving a percentage.

`parse_close_shape` asserts the mined CDF reproduces every published statistic of that
752-movement population -- the file's own falsifiability gate. This is what stops a re-mine
against a different population from silently changing the close.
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

    population:     int                              # 752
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
        f"`python tools/mine_close_shape.py`")
    _CACHE[key] = parse_close_shape(data=yaml.safe_load(path.read_text(encoding="utf-8")),
                                    source=str(path))
    return _CACHE[key]
