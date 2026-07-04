"""Single-gap figure selection: rank, weighted draw, anti-planing mirror.

`_fill_gap` shapes ONE gap of grid positions with a single best-ranked figure;
it was 63 statements and is decomposed here (for M008) into a ranking pass
(`_rank_gap_candidates`), a weighted Rule-of-Three draw (`_choose_figure`) and
the #0095 anti-planing mirror (`_write_anti_planing`), each behaviour-identical
to the block it replaces. Split out of `figure_select`; `_fill_gap` is
re-imported there and by the tiling engine.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from episode.figure_select_geometry import (
    _inverted_interior,
    _snap_to_chord_tone,
    _unit_interval,
)
from episode.figure_select_vocab import Figure, _DENSITY_RANK
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import slot_at


def _blocked_by_history(fig: Figure, prior: list[str]) -> bool:
    """Rule of Three (Andante figuration lesson): a figure may
    sequence at most twice in a row; a non-repeatable figure may not
    even do that."""
    if not prior or prior[-1] != fig.name:
        return False
    if not fig.repeatable:
        return True
    return len(prior) >= 2 and prior[-2] == fig.name


def _figure_planes(fig: Figure, leader_signs: tuple[int, ...] | None) -> bool:
    """True when *fig* would reproduce the co-aligned leader's direction
    sequence (organum, #0095). False when no leader gap constrains this one."""
    return leader_signs is not None and fig.contour_signs == leader_signs


def _rank_gap_candidates(
    *,
    tables: list[dict[int, tuple[Figure, ...]]],
    delta: int,
    gap_len: int,
    mode: str,
    slot_raised: bool,
    in_cadence_zone: bool,
    density_pref: str,
    gap_durs: tuple[Fraction, ...],
    leader_signs: tuple[int, ...] | None,
) -> list[tuple[tuple[int, int, int, int], Figure]]:
    """Figures that fit the gap exactly and survive the mode/leading-tone/
    cadence filters, each paired with its ranking tier. The bass table takes
    precedence for the bass voice (first table yielding candidates wins)."""
    ranked: list[tuple[tuple[int, int, int, int], Figure]] = []
    for table in tables:
        for fig in table.get(delta, ()):
            # Exact fit only: the figure's notes map one-to-one
            # onto the gap positions, departure and arrival on the
            # knots. (Arrival-anchored shorter figures were tried
            # and rejected: the mid-gap return to the departure
            # pitch manufactures the very leap the vocabulary
            # exists to remove.)
            if len(fig.degrees) != gap_len:
                continue
            if mode == "minor" and not fig.minor_safe:
                continue
            if fig.requires_leading_tone and not slot_raised:
                continue
            if in_cadence_zone and not fig.cadential_safe:
                continue
            duration_mismatch: int = int(
                fig.durations is not None and fig.durations != gap_durs
            )
            # #0095: planing against the leader is the FIRST tier key, so
            # every direction-independent figure outranks every planing
            # one; ties within a tier still resolve on smoothness/density.
            tier: tuple[int, int, int, int] = (
                int(_figure_planes(fig=fig, leader_signs=leader_signs)),
                int(not fig.is_smooth),
                abs(
                    _DENSITY_RANK[fig.max_density]
                    - _DENSITY_RANK[density_pref]
                ),
                duration_mismatch,
            )
            ranked.append((tier, fig))
        if ranked:
            break  # bass table takes precedence for the bass voice
    return ranked


def _choose_figure(
    *,
    ranked: list[tuple[tuple[int, int, int, int], Figure]],
    recent: tuple[str, ...],
    names: list[str],
    onset_a: Fraction,
    delta: int,
    pl_a: int,
    bass: bool,
) -> Figure:
    """Weighted draw from the best tier, Rule of Three applied. Blocked
    figures fall through to worse tiers before being tolerated at all (a
    forced repeat beats no figure); if every candidate is history-blocked,
    tolerate the repeat from the best tier rather than leave the gap shapeless."""
    prior: list[str] = list(recent) + names
    chosen: Figure | None = None
    for tier_key in sorted({t for t, _f in ranked}):
        pool: list[Figure] = sorted(
            (f for t, f in ranked
             if t == tier_key and not _blocked_by_history(
                 fig=f, prior=prior,
             )),
            key=lambda f: f.name,
        )
        if pool:
            total: float = sum(f.weight for f in pool)
            x: float = _unit_interval(
                token=(
                    f"{onset_a}|{delta}|{pl_a}"
                    f"|{bass}|{len(prior)}"
                ),
            ) * total
            for f in pool:
                x -= f.weight
                if x <= 0:
                    chosen = f
                    break
            chosen = chosen if chosen is not None else pool[-1]
            break
    if chosen is None:
        # Every candidate is history-blocked: tolerate the repeat
        # from the best tier rather than leave the gap shapeless.
        best_tier: tuple[int, int, int, int] = min(t for t, _f in ranked)
        chosen = sorted(
            (f for t, f in ranked if t == best_tier),
            key=lambda f: f.name,
        )[0]
    return chosen


def _write_anti_planing(
    *,
    chosen: Figure,
    a: int,
    deg_a: int,
    pl_a: int,
    delta: int,
    deg_len: int,
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    names: list[str],
    anti_planing: list[int | None],
) -> tuple[int, ...]:
    """Mirror *chosen*'s interior about the straight line through the gap
    endpoints and write it to the anti-planing channel, so the follower runs
    CONTRARY to the leader while keeping the same departure and arrival knots,
    snapping each mirrored target to the slot's nearest chord tone so the
    inverted shape stays consonant (#0095). Returns the realised mirror contour,
    reported so the NEXT voice sees the true shape, not the copied figure."""
    inverted: tuple[int, ...] = _inverted_interior(
        degrees=chosen.degrees, delta=delta,
    )
    snapped: list[int] = [0]
    for i in range(1, deg_len - 1):
        onset_i: Fraction = grid.positions[a + i][0]
        ap: int = _snap_to_chord_tone(
            pl_lin=pl_a + inverted[i], onset=onset_i,
            deg_a=deg_a, pl_a=pl_a,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
        )
        anti_planing[a + i] = ap
        snapped.append(ap - pl_a)
    snapped.append(delta)
    names.append(f"{chosen.name}~inverted")
    # The realised contour the follower is now pulled toward, reported so
    # the NEXT voice (if any) sees the true shape, not the copied figure.
    return tuple(
        (b > a_) - (b < a_) for a_, b in zip(snapped, snapped[1:])
    )


def _fill_gap(
    *,
    a: int,
    b: int,
    pl_a: int,
    deg_a: int,
    delta: int,
    onset_a: Fraction,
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
    leader_signs: tuple[int, ...] | None = None,
    anti_planing: list[int | None] | None = None,
) -> tuple[int, ...] | None:
    """Shape ONE gap of grid positions [a, b] (departure pitch level
    pl_a, arrival pl_a + delta) with a single best-ranked figure. Writes
    the interior targets and appends the chosen figure name in place.
    Returns the placed figure's contour signs, or None when no figure was
    placed (no exactly-fitting candidate survives the filters -> gap left
    untouched).

    Texture independence (#0095): *leader_signs* are the co-aligned
    leader gap's contour signs (None when no leader gap shares this onset
    and span). A candidate whose own signs equal them would plane into
    organum; it is demoted behind every direction-independent figure. If
    an independent figure exists it is chosen normally. If the only span-
    fitting figure still planes (several intervals hold exactly one), its
    interior is MIRRORED about the gap's straight line and written to
    *anti_planing* -- a strong solver pull that drives the follower
    contrary to the leader where the weak ordinary figure pull could not."""
    gap_len: int = b - a + 1
    if gap_len < 3:
        return None
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset_a)
    slot_raised: bool = bool(slot.raised_natural_pcs)
    phrase_frac: float = phrase_start + (
        (phrase_end - phrase_start) * (a / max(n - 1, 1))
    )
    in_cadence_zone: bool = phrase_frac >= cadence_onset
    gap_durs: tuple[Fraction, ...] = tuple(
        d for _o, d in grid.positions[a:b + 1]
    )
    ranked: list[tuple[tuple[int, int, int, int], Figure]] = _rank_gap_candidates(
        tables=tables, delta=delta, gap_len=gap_len, mode=mode,
        slot_raised=slot_raised, in_cadence_zone=in_cadence_zone,
        density_pref=density_pref, gap_durs=gap_durs, leader_signs=leader_signs,
    )
    if not ranked:
        return None
    chosen: Figure = _choose_figure(
        ranked=ranked, recent=recent, names=names, onset_a=onset_a,
        delta=delta, pl_a=pl_a, bass=bass,
    )
    # #0095: if the only figure that fits this co-aligned gap still planes
    # with the leader, do not copy it -- the demotion above means `chosen`
    # planes only when no direction-independent candidate exists at all (for
    # several intervals the table holds exactly one figure of a given span).
    deg_len: int = len(chosen.degrees)
    if _figure_planes(fig=chosen, leader_signs=leader_signs):
        assert anti_planing is not None, (
            "a planing figure can only be reached when leader_signs is set, "
            "and that caller always supplies the anti_planing channel"
        )
        return _write_anti_planing(
            chosen=chosen, a=a, deg_a=deg_a, pl_a=pl_a, delta=delta,
            deg_len=deg_len, grid=grid, harmonic_grid=harmonic_grid,
            frame_key=frame_key, names=names, anti_planing=anti_planing,
        )
    for i in range(1, deg_len - 1):
        targets[a + i] = pl_a + chosen.degrees[i]
    names.append(chosen.name)
    return chosen.contour_signs
