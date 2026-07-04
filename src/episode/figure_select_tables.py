"""YAML-backed diminution-figure tables (melodic + bass) and their caches.

The module-level `_melodic_cache`/`_bass_cache` globals and the two cached
loaders are the production figure source: populated from `data/figuration/`
on first call and persisted, so the real path is byte-for-byte the pre-port
path. Split out of `figure_select` for M008; the loaders, `FigureSource`
implementation and `DEFAULT_FIGURE_SOURCE` are re-exported there so their
public import paths are unchanged.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import FIGURE_MAX_LEN
from episode.figure_select_vocab import Figure

_FIGURATION_DIR: Path = (
    Path(__file__).resolve().parents[2] / "data" / "figuration"
)

_melodic_cache: dict[int, tuple[Figure, ...]] | None = None
_bass_cache: dict[int, tuple[Figure, ...]] | None = None


def load_melodic_figures() -> dict[int, tuple[Figure, ...]]:
    """Per-interval melodic table from data/figuration/diminutions/."""
    global _melodic_cache
    if _melodic_cache is not None:
        return _melodic_cache
    table: dict[int, list[Figure]] = {}
    dim_dir: Path = _FIGURATION_DIR / "diminutions"
    files: list[Path] = sorted(dim_dir.glob("*.yaml"))
    assert files, f"no diminution files under {dim_dir}"
    for path in files:
        with path.open(encoding="utf-8") as fh:
            doc: dict = yaml.safe_load(fh)
        assert isinstance(doc, dict) and "delta" in doc and "entries" in doc, (
            f"{path.name}: needs top-level 'delta' and 'entries'"
        )
        delta: int = int(doc["delta"])
        for e in doc["entries"]:
            fig: Figure = Figure(
                name=str(e["name"]),
                degrees=tuple(int(d) for d in e["degrees"]),
                weight=float(e["weight"]),
                cadential_safe=bool(e["cadential_safe"]),
                minor_safe=bool(e["minor_safe"]),
                requires_leading_tone=bool(e["requires_leading_tone"]),
                max_density=str(e["max_density"]),
                durations=None,
                repeatable=bool(e["repeatable"]),
            )
            assert fig.delta == delta, (
                f"{path.name}:{fig.name}: degrees end at {fig.delta}, "
                f"file declares delta {delta}"
            )
            assert len(fig.degrees) <= FIGURE_MAX_LEN, (
                f"{path.name}:{fig.name}: {len(fig.degrees)} positions "
                f"exceeds FIGURE_MAX_LEN {FIGURE_MAX_LEN}; raise the "
                f"constant (the gap-tiling trigger keys off it)"
            )
            table.setdefault(delta, []).append(fig)
    _melodic_cache = {d: tuple(figs) for d, figs in table.items()}
    return _melodic_cache


def load_bass_figures() -> dict[int, tuple[Figure, ...]]:
    """Bass table from data/figuration/bass_diminutions.yaml, keyed by
    each figure's ACTUAL span (degrees[-1]), not its section name."""
    global _bass_cache
    if _bass_cache is not None:
        return _bass_cache
    path: Path = _FIGURATION_DIR / "bass_diminutions.yaml"
    assert path.exists(), f"bass diminution table not found: {path}"
    with path.open(encoding="utf-8") as fh:
        doc: dict = yaml.safe_load(fh)
    assert isinstance(doc, dict) and doc, f"{path.name}: empty"
    density_by_character: dict[str, str] = {
        "energetic": "high", "plain": "medium", "sustained": "low",
    }
    table: dict[int, list[Figure]] = {}
    for section, entries in doc.items():
        assert isinstance(entries, list), f"{path.name}:{section}: not a list"
        for e in entries:
            if len(e["degrees"]) < 2:
                # Single-note sustain figures cannot shape a knot gap.
                continue
            character: str = str(e["character"])
            assert character in density_by_character, (
                f"{path.name}:{e['name']}: character {character!r}"
            )
            durations: tuple[Fraction, ...] = tuple(
                Fraction(int(d.split("/")[0]), int(d.split("/")[1]))
                for d in e["durations"]
            )
            fig: Figure = Figure(
                name=str(e["name"]),
                degrees=tuple(int(d) for d in e["degrees"]),
                weight=1.0,
                cadential_safe=True,
                minor_safe=True,
                requires_leading_tone=False,
                max_density=density_by_character[character],
                durations=durations,
            )
            table.setdefault(fig.delta, []).append(fig)
    _bass_cache = {d: tuple(figs) for d, figs in table.items()}
    return _bass_cache


class _CachedFigureSource:
    """The production `FigureSource`: delegates to the module-level cached
    loaders (`load_melodic_figures`/`load_bass_figures`), so the real path is
    byte-for-byte the pre-port path -- the same `_melodic_cache`/`_bass_cache`
    globals, populated from `data/figuration/` on first call and persisted.
    Stateless (the state is the module caches), so one shared instance is safe,
    exactly as `NULL_TRACER` is shared (tracer.py)."""

    def melodic_figures(self) -> dict[int, tuple[Figure, ...]]:
        return load_melodic_figures()

    def bass_figures(self) -> dict[int, tuple[Figure, ...]]:
        return load_bass_figures()


# The production figure source the pure entry defaults to (a stateless
# singleton over the module caches, shareable like NULL_TRACER).
DEFAULT_FIGURE_SOURCE: _CachedFigureSource = _CachedFigureSource()
