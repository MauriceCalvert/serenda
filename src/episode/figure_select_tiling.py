"""Over-long-gap tiling: split a wide gap into figure-shaped segments (#0042).

A gap wider than the longest figure (FIGURE_MAX_LEN) is TILED into
chord-tone-bounded segments, each shaped on its own by the ordinary per-gap
selection. Split out of `figure_select` for M008; `_tile_gap` is re-imported
there.
"""
from __future__ import annotations

from common.constants import FIGURE_TILE_SEG_POSITIONS
from common.domain import HarmonicGrid
from episode.figure_select_gapfill import _fill_gap
from episode.figure_select_geometry import _degree_of_pl, _snap_to_chord_tone
from episode.figure_select_vocab import Figure
from episode.rhythm_transform import TransformedGrid


def _segment_bounds(a: int, b: int, seg: int) -> list[int]:
    """Split grid positions [a, b] into *seg* consecutive segments of
    >= 3 positions each (sharing one boundary position with the next),
    as even as the span allows. Returns the seg+1 boundary indices."""
    span: int = b - a
    base: int = span // seg
    assert base >= 2, f"segment span {span} cannot hold {seg} 3-position tiles"
    rem: int = span % seg
    bounds: list[int] = [a]
    cur: int = a
    for i in range(seg):
        cur += base + (1 if i < rem else 0)
        bounds.append(cur)
    assert bounds[-1] == b, f"segment bounds {bounds} do not reach {b}"
    return bounds


def _tile_gap(
    *,
    a: int,
    b: int,
    pl_a: int,
    deg_a: int,
    pl_b: int,
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mode: str,
    density_pref: str,
    phrase_start: float,
    phrase_end: float,
    cadence_onset: float,
    n: int,
    tables: list[dict[int, tuple[Figure, ...]]],
    bass: bool,
    recent: tuple[str, ...],
    targets: list[int | None],
    names: list[str],
) -> None:
    """Tile an over-long gap [a, b] with a sequence of figures (#0042).

    The gap is split into segments of about FIGURE_TILE_SEG_POSITIONS
    positions; each interior boundary is placed on the chord tone
    nearest the straight-line pitch interpolation between the endpoints,
    becoming a SOFT figure target (never a hard solver knot, so the
    episode solve stays exactly as feasible as with the two endpoint
    knots alone). Each segment is then shaped by the ordinary per-gap
    selection -- a segment whose (interval, length) has no figure is
    simply left to the solver's free fill."""
    span: int = b - a
    seg: int = max(2, round(span / (FIGURE_TILE_SEG_POSITIONS - 1)))
    seg = min(seg, span // 2)  # every segment keeps >= 3 positions
    bounds: list[int] = _segment_bounds(a=a, b=b, seg=seg)

    # Interior boundary pitch levels: chord tone nearest the line a->b.
    pls: list[int] = [pl_a]
    for w in bounds[1:-1]:
        pl_lin: int = pl_a + round((pl_b - pl_a) * (w - a) / span)
        pls.append(_snap_to_chord_tone(
            pl_lin=pl_lin, onset=grid.positions[w][0], deg_a=deg_a,
            pl_a=pl_a, harmonic_grid=harmonic_grid, frame_key=frame_key,
        ))
    pls.append(pl_b)

    # Pin each interior boundary as a soft target so the segments connect
    # through the chosen chord tone even where a segment is free-filled.
    for idx, w in enumerate(bounds[1:-1], start=1):
        targets[w] = pls[idx]

    for i in range(seg):
        wa: int = bounds[i]
        wb: int = bounds[i + 1]
        _fill_gap(
            a=wa, b=wb, pl_a=pls[i],
            deg_a=_degree_of_pl(deg_a=deg_a, pl_a=pl_a, pl=pls[i]),
            delta=pls[i + 1] - pls[i], onset_a=grid.positions[wa][0],
            grid=grid, harmonic_grid=harmonic_grid, frame_key=frame_key,
            mode=mode, density_pref=density_pref, phrase_start=phrase_start,
            phrase_end=phrase_end, cadence_onset=cadence_onset, n=n,
            tables=tables, bass=bass, recent=recent, targets=targets,
            names=names,
        )
