"""Diminution-figure selection for episode knot gaps (v1_4 Phase F).

Wires the Quantz/CPE Bach vocabulary (data/figuration) into the
episode solver as reward-shaped path templates (OD-1 route A): for
each gap between consecutive skeleton knots, the figure whose span
equals the knot interval and whose length fits the gap exactly is
selected by attribute filters and deterministic ranking; its degree
path becomes per-position pitch-level targets the solver is rewarded
for following. Counterpoint costs still price every note -- a figure
never overrides dissonance treatment, parallels or spacing.

Filters line up with the v1.2 machinery:
- minor_safe against the episode frame's mode;
- requires_leading_tone against the HarmonicGrid slot's declared
  raises (the OD-1/B2 warrant);
- cadential_safe against the phrase position (the solver's
  cadence_onset zone);
- max_density against the repetition's rhythm-transform class (the
  tension curve selects the transform -- v1_1 item 3a -- so density
  follows tension transitively).

The bass table (bass_diminutions.yaml, M6) serves the lower voice:
its figures carry fixed durations, which rank a figure up when they
match the gap's grid durations exactly (the motor patterns land on
the grids the transforms actually emit).

Structure (M008): the value type and provider protocol live in
`figure_select_vocab`; the YAML-backed tables and cached source in
`figure_select_tables`; the pure integer/geometry helpers in
`figure_select_geometry`; the single-gap ranking/draw/anti-planing in
`figure_select_gapfill`; the over-long-gap tiler in `figure_select_tiling`.
This module keeps the public entry `figure_targets_for_voice` and re-exports
every symbol external callers resolve from `episode.figure_select`.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import FIGURE_TILE_MIN_GAP
from common.domain import HarmonicGrid
from episode.episode_solver import EpisodeKnot
from episode.figure_select_gapfill import _fill_gap
from episode.figure_select_tables import (
    DEFAULT_FIGURE_SOURCE,
    load_bass_figures,
    load_melodic_figures,
)
from episode.figure_select_tiling import _tile_gap
from episode.figure_select_vocab import (
    DENSITY_BY_TRANSFORM_TYPE,
    _DENSITY_RANK,
    Figure,
    FigureSource,
)
from episode.rhythm_transform import TransformedGrid


def figure_targets_for_voice(
    knots: list[EpisodeKnot],
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mode: str,
    density_pref: str,
    phrase_start: float,
    phrase_end: float,
    cadence_onset: float,
    bass: bool,
    recent: tuple[str, ...] = (),
    leader_contours: dict[Fraction, tuple[int, ...]] | None = None,
    figures: FigureSource = DEFAULT_FIGURE_SOURCE,
) -> tuple[
    list[int | None], list[str], dict[Fraction, tuple[int, ...]],
    list[int | None],
]:
    """Per-grid-position figure targets (None = no figure) + names +
    the per-gap contour map this voice realised + per-position
    anti-planing targets (#0095; None where no inversion was forced).

    For each consecutive knot pair with free positions between, a
    figure fitting the gap exactly is drawn from the best-ranked
    equivalence class, weighted by the table's historical-frequency
    weights via a stable hash of the gap's coordinates -- "style is
    the distribution of figures, not their legality" (Andante
    figuration.md): an argmax played the same figure for the same
    interval forever. *recent* is the voice's selection history from
    earlier repetitions; the Rule of Three blocks a third consecutive
    statement of the same figure. Fully deterministic per piece.

    Texture independence (#0095, D010 PREVENT): *leader_contours* maps a
    co-rendered leader gap's start onset to the leader figure's contour
    signs (`Figure.contour_signs`). When the follower fills a gap whose
    onset AND span match a leader gap and the only surviving candidate
    would reproduce the leader's direction sequence, both voices fuse
    into one thickened line moving in parallel (organum). The selection
    rejects a planing candidate and prefers a direction-independent one;
    if no independent figure of the right span exists (several intervals
    hold exactly one), it substitutes the figure's MIRROR contour on the
    anti-planing channel, which the solver pulls toward strongly enough to
    win against the leader's contour. The returned contour map lets the
    caller pass THIS voice's contours down to the next voice it renders
    against. None (the leader's own call) applies no constraint.
    """
    assert density_pref in _DENSITY_RANK, f"density_pref {density_pref!r}"
    n: int = len(grid.positions)
    targets: list[int | None] = [None] * n
    anti_planing: list[int | None] = [None] * n
    names: list[str] = []
    contours: dict[Fraction, tuple[int, ...]] = {}

    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(grid.positions)
    }
    placed: list[EpisodeKnot] = sorted(
        (k for k in knots if k.onset in onset_to_idx),
        key=lambda k: k.onset,
    )
    tables: list[dict[int, tuple[Figure, ...]]] = (
        [figures.bass_figures(), figures.melodic_figures()] if bass
        else [figures.melodic_figures()]
    )

    for k_a, k_b in zip(placed, placed[1:]):
        a: int = onset_to_idx[k_a.onset]
        b: int = onset_to_idx[k_b.onset]
        gap_len: int = b - a + 1
        if gap_len < 3:
            continue  # no free positions to shape
        # Independence is asserted only where the follower's gap shares
        # BOTH the leader's start onset AND its span (#0095): an off-grid
        # gap already differs in attack, so it cannot plane.
        lead_signs: tuple[int, ...] | None = (
            leader_contours.get(k_a.onset)
            if leader_contours is not None else None
        )
        if lead_signs is not None and len(lead_signs) != gap_len - 1:
            lead_signs = None
        placed_signs: tuple[int, ...] | None = _fill_gap(
            a=a, b=b, pl_a=k_a.pitch_level, deg_a=k_a.degree,
            delta=k_b.pitch_level - k_a.pitch_level, onset_a=k_a.onset,
            grid=grid, harmonic_grid=harmonic_grid, frame_key=frame_key,
            mode=mode, density_pref=density_pref, phrase_start=phrase_start,
            phrase_end=phrase_end, cadence_onset=cadence_onset, n=n,
            tables=tables, bass=bass, recent=recent, targets=targets,
            names=names, leader_signs=lead_signs, anti_planing=anti_planing,
        )
        if placed_signs is not None:
            contours[k_a.onset] = placed_signs
            continue
        # No single figure spans the gap. A gap wider than the longest
        # figure (FIGURE_MAX_LEN) -- the episode's directed free tail is
        # one such two-knot span -- is TILED into chord-tone-bounded
        # segments, each shaped on its own; a smaller unfillable gap is
        # left to the solver's free fill.
        if gap_len >= FIGURE_TILE_MIN_GAP:
            _tile_gap(
                a=a, b=b, pl_a=k_a.pitch_level, deg_a=k_a.degree,
                pl_b=k_b.pitch_level, grid=grid, harmonic_grid=harmonic_grid,
                frame_key=frame_key, mode=mode, density_pref=density_pref,
                phrase_start=phrase_start, phrase_end=phrase_end,
                cadence_onset=cadence_onset, n=n, tables=tables, bass=bass,
                recent=recent, targets=targets, names=names,
            )

    return targets, names, contours, anti_planing
