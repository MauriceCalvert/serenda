"""The mined chord-quality artefact, loaded and checked (S18, #0290).

`data/grammars/chord_quality.yaml` -- produced by `tools/research/mine_chord_quality.py` over the
prelude SLICE. Three products, because S18 needs three different things:

  * `rows` -- pooled P(quality | degree, mode). The conditional SHAPE is the grammar and
    is shared: degree 5 is dominant-flavoured in every prelude. Q1b draws from this.
  * `marginal` -- pooled P(quality), used for exactly one thing: the denominator of Q1b's
    tilt. Without it the piece profile would multiply the conditional rows twice over.
  * `profiles` -- one row per movement, that movement's own quality shares. Q1a blends
    k >= 3 of these (R4e) so the piece has its own colour rather than the corpus mean.

External data, so every field is checked here and never again: a share that is not a
share, a row that does not sum to 1, a quality outside the vocabulary, a profile matrix
too small to blend. The alternative is a silently-wrong distribution, which is the one
failure mode a generator cannot report on itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from axis_draw.axis_artefact import parse_corpus_stamp
from common.constants import HULL_MIN_POPULATION
from theory.chord_spelling import QUALITIES

# A row's shares are rounded to 4 places by the mine, so a row of eight sums to 1 only to
# within the accumulated rounding. Eight values at +/- 5e-5 bound the error at 4e-4; this
# leaves an order of magnitude of headroom without admitting a row that is actually wrong.
_SUM_TOLERANCE: float = 2e-3
_MODES: tuple[str, ...] = ("major", "minor")


@dataclass(frozen=True)
class MovementProfile:
    """One movement's own quality shares -- a row of the Q1a blend matrix."""

    movement: int
    work: str          # the quote gate groups on this (S6.7), never on the movement
    chords: int
    shares: tuple[float, ...]   # in QualityTable.qualities order; sums to 1


@dataclass(frozen=True)
class QualityTable:
    """The whole artefact: the shared conditional grammar plus the blendable population."""

    qualities: tuple[str, ...]
    marginal: dict[str, float]
    rows: dict[str, dict[str, dict[str, float]]]   # mode -> degree label -> quality -> p
    profiles: tuple[MovementProfile, ...]
    population: dict[str, object]

    def row(self, *, mode: str, degree: str) -> dict[str, float]:
        """The pooled conditional row for one (degree, mode).

        A missing row is a THROW, never a default (L021): it means the planner walked to a
        degree the corpus never attests in this slice, and inventing a distribution for it
        would put unmeasured harmony into the piece under the appearance of a measurement.
        """
        assert mode in self.rows, f"mode must be one of {_MODES}, got {mode!r}"
        assert degree in self.rows[mode], (
            f"no mined quality row for degree {degree!r} in {mode}; the slice attests "
            f"{sorted(self.rows[mode])}. A degree without a row is not a degree this "
            f"corpus plays -- fix the caller or re-mine, never substitute a default")
        return self.rows[mode][degree]


def _checked_shares(*, raw: object, qualities: tuple[str, ...], source: str,
                    where: str) -> dict[str, float]:
    """One share vector: every quality present, each in [0, 1], summing to 1."""
    assert isinstance(raw, dict), (
        f"{source}: {where} must be a mapping, got {type(raw).__name__}")
    out: dict[str, float] = {}
    for quality in qualities:
        value = raw.get(quality)
        assert isinstance(value, (int, float)) and not isinstance(value, bool), (
            f"{source}: {where} has no numeric share for {quality!r}; the vector must "
            f"carry every quality in `qualities`, measured zeros included")
        assert 0.0 <= float(value) <= 1.0, (
            f"{source}: {where} share for {quality!r} is {value}, outside [0, 1]")
        out[quality] = float(value)
    total = sum(out.values())
    assert abs(total - 1.0) <= _SUM_TOLERANCE, (
        f"{source}: {where} sums to {total:.6f}, not 1 (tolerance {_SUM_TOLERANCE}); "
        f"a share vector that does not sum to 1 is not a distribution")
    return out


def _checked_profiles(*, raw: object, qualities: tuple[str, ...],
                      source: str) -> tuple[MovementProfile, ...]:
    """The blend matrix: [movement, work, n, share...] per row, ascending by movement."""
    assert isinstance(raw, list) and raw, (
        f"{source}: `profiles` must be a non-empty list")
    width: int = 3 + len(qualities)
    out: list[MovementProfile] = []
    for row in raw:
        assert isinstance(row, list) and len(row) == width, (
            f"{source}: a profile row must be [movement, work, n, "
            f"{len(qualities)} shares] = {width} items, got {row!r}")
        shares = _checked_shares(
            raw=dict(zip(qualities, row[3:])), qualities=qualities, source=source,
            where=f"profile for movement {row[0]}")
        out.append(MovementProfile(
            movement=int(row[0]), work=str(row[1]), chords=int(row[2]),
            shares=tuple(shares[q] for q in qualities)))
    assert len(out) >= HULL_MIN_POPULATION, (
        f"{source}: {len(out)} profile(s), below HULL_MIN_POPULATION "
        f"({HULL_MIN_POPULATION}); the R4e hull blend needs a population, not a handful")
    assert len({p.work for p in out}) >= 2, (
        f"{source}: every profile belongs to work {out[0].work!r}; the quote gate (S6.7) "
        f"needs at least two witness groups or no blend it returns is quote-free")
    return tuple(out)


def load_quality_table(*, path: Path) -> QualityTable:
    """Read and fully validate the artefact. Throws on anything it cannot trust."""
    assert path.is_file(), (
        f"chord-quality artefact not found: {path}. Mine it with "
        f"`python tools/research/mine_chord_quality.py` -- there is no built-in table to fall "
        f"back to, because an authored quality distribution is exactly what S18 forbids")
    source: str = str(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict), (
        f"{source}: the artefact must be a YAML mapping, got {type(raw).__name__}")
    # A009: the PLANNER-side stamp reader, the same one genre_length and close_shape use.
    # `analysis.io.corpus_provenance` is upstream -- analysis produces data/, the planner
    # consumes it, and the import may not point back up.
    parse_corpus_stamp(raw=raw.get("corpus"), source=source)
    qualities_raw = raw.get("qualities")
    assert isinstance(qualities_raw, list) and qualities_raw, (
        f"{source}: `qualities` must be a non-empty list")
    qualities: tuple[str, ...] = tuple(str(q) for q in qualities_raw)
    unknown = set(qualities) - QUALITIES
    assert not unknown, (
        f"{source}: `qualities` names {sorted(unknown)}, outside the theory vocabulary "
        f"{sorted(QUALITIES)}; the artefact and the engine disagree about the words")
    assert len(set(qualities)) == len(qualities), (
        f"{source}: `qualities` repeats a name: {qualities}")
    rows_raw = raw.get("rows")
    assert isinstance(rows_raw, dict) and set(rows_raw) == set(_MODES), (
        f"{source}: `rows` must carry exactly {list(_MODES)}, got "
        f"{sorted(rows_raw) if isinstance(rows_raw, dict) else type(rows_raw).__name__}")
    rows: dict[str, dict[str, dict[str, float]]] = {}
    for mode in _MODES:
        assert isinstance(rows_raw[mode], dict) and rows_raw[mode], (
            f"{source}: rows.{mode} must be a non-empty mapping")
        rows[mode] = {
            str(degree): _checked_shares(
                raw=row, qualities=qualities, source=source,
                where=f"rows.{mode}.{degree}")
            for degree, row in rows_raw[mode].items()
        }
    return QualityTable(
        qualities=qualities,
        marginal=_checked_shares(
            raw=raw.get("marginal"), qualities=qualities, source=source,
            where="marginal"),
        rows=rows,
        profiles=_checked_profiles(
            raw=raw.get("profiles"), qualities=qualities, source=source),
        population=dict(raw.get("population") or {}),
    )
