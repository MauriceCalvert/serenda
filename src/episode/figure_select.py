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
"""
from __future__ import annotations

import hashlib
import typing
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import (
    FIGURE_MAX_LEN,
    FIGURE_TILE_MIN_GAP,
    FIGURE_TILE_SEG_POSITIONS,
    FIGURE_TILE_SNAP_MAX,
)
from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import chord_degrees_in_frame, slot_at

_FIGURATION_DIR: Path = (
    Path(__file__).resolve().parents[2] / "data" / "figuration"
)

_DENSITY_RANK: dict[str, int] = {"low": 0, "medium": 1, "high": 2}

# Rhythm-transform class -> preferred figure density. The planner
# selects transforms from the tension curve (v1_1 item 3a), so this
# table is the tension coupling.
DENSITY_BY_TRANSFORM_TYPE: dict[str, str] = {
    "diminish": "high",
    "original": "medium",
    "augment": "low",
}


@dataclass(frozen=True)
class Figure:
    """One diminution figure, melodic or bass."""
    name: str
    degrees: tuple[int, ...]          # relative diatonic offsets; [0] == 0
    weight: float
    cadential_safe: bool
    minor_safe: bool
    requires_leading_tone: bool
    max_density: str                  # "low" | "medium" | "high"
    durations: tuple[Fraction, ...] | None  # bass figures only
    repeatable: bool = True           # may this figure sequence?

    def __post_init__(self) -> None:
        assert len(self.degrees) >= 2, f"{self.name}: needs >= 2 notes"
        assert self.degrees[0] == 0, f"{self.name}: degrees[0] must be 0"
        assert self.max_density in _DENSITY_RANK, (
            f"{self.name}: max_density {self.max_density!r}"
        )
        assert self.durations is None or (
            len(self.durations) == len(self.degrees)
        ), f"{self.name}: durations/degrees length mismatch"

    @property
    def delta(self) -> int:
        return self.degrees[-1]

    @property
    def is_smooth(self) -> bool:
        """True when every internal move is a step or a third -- the
        passing-motion shapes the leap census wants. Arpeggiated and
        broken figures rank below these (the vocabulary exists to
        fill leaps with steps, not to add more leaps)."""
        return all(
            abs(b - a) <= 2
            for a, b in zip(self.degrees, self.degrees[1:])
        )

    @property
    def contour_signs(self) -> tuple[int, ...]:
        """The per-step direction signs of the realised contour: +1 up,
        -1 down, 0 a repeat. Two figures fused into organum (#0095) iff
        they span the same number of grid positions AND share this
        sequence -- same attack grid, same direction at every attack."""
        return tuple(
            (b > a) - (b < a)
            for a, b in zip(self.degrees, self.degrees[1:])
        )


class FigureSource(typing.Protocol):
    """The diminution-figure table provider behind the gap-fill / tiling /
    anti-planing engine (Phase 3 service port). `figure_targets_for_voice`
    takes one as a keyword parameter defaulting to `DEFAULT_FIGURE_SOURCE`, so
    the pure selection logic no longer reaches the module-global YAML caches
    (`_melodic_cache`/`_bass_cache`): the tables are an injected dependency, and
    a test drives selection on a small known figure set. Both methods return
    the per-interval table keyed by figure span (`Figure.delta`)."""

    def melodic_figures(self) -> dict[int, tuple[Figure, ...]]: ...

    def bass_figures(self) -> dict[int, tuple[Figure, ...]]: ...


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


def _unit_interval(token: str) -> float:
    """Stable hash of *token* into [0, 1). Not RNG (A005): pure
    arithmetic on the gap's own coordinates, identical every run."""
    digest: bytes = hashlib.md5(token.encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big") / 2 ** 64


def _blocked_by_history(fig: Figure, prior: list[str]) -> bool:
    """Rule of Three (Andante figuration lesson): a figure may
    sequence at most twice in a row; a non-repeatable figure may not
    even do that."""
    if not prior or prior[-1] != fig.name:
        return False
    if not fig.repeatable:
        return True
    return len(prior) >= 2 and prior[-2] == fig.name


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

    def planes(fig: Figure) -> bool:
        return leader_signs is not None and fig.contour_signs == leader_signs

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
                int(planes(fig)),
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
    if not ranked:
        return None

    # Weighted draw from the best tier, Rule of Three applied.
    # Blocked figures fall through to worse tiers before being
    # tolerated at all (a forced repeat beats no figure).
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

    # #0095: if the only figure that fits this co-aligned gap still planes
    # with the leader, do not copy it -- the demotion above means `chosen`
    # planes only when no direction-independent candidate exists at all (for
    # several intervals the table holds exactly one figure of a given span).
    # Mirror the figure's interior about the straight line through the gap
    # endpoints, so the follower's interior runs CONTRARY to the leader's
    # while keeping the same departure and arrival knots, snapping each
    # mirrored target to the slot's nearest chord tone so the inverted shape
    # stays consonant. Written to the dedicated anti-planing channel, which
    # the solve pulls toward far more strongly than the ordinary figure pull
    # (it must overcome the leader's contour that manufactures the organum).
    deg_len: int = len(chosen.degrees)
    if planes(chosen):
        assert anti_planing is not None, (
            "a planing figure can only be reached when leader_signs is set, "
            "and that caller always supplies the anti_planing channel"
        )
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

    for i in range(1, deg_len - 1):
        targets[a + i] = pl_a + chosen.degrees[i]
    names.append(chosen.name)
    return chosen.contour_signs


def _inverted_interior(degrees: tuple[int, ...], delta: int) -> tuple[int, ...]:
    """Reflect a figure's interior degrees about the straight line through
    its endpoints (0 -> delta over len-1 positions), so a follower forced
    onto the leader's lone fitting figure traces the MIRROR contour
    (contrary motion) instead of copying it (#0095). The endpoints (the
    knots) are preserved exactly. Pure integer reflection: target[i] =
    round(2 * line[i]) - degrees[i] with line[i] = delta * i / (len-1)."""
    n: int = len(degrees)
    assert n >= 3, f"need an interior to invert, got {n} degrees"
    out: list[int] = [0]
    for i in range(1, n - 1):
        line2: int = round(2 * delta * i / (n - 1))
        out.append(line2 - degrees[i])
    out.append(delta)
    return tuple(out)


def _degree_of_pl(deg_a: int, pl_a: int, pl: int) -> int:
    """The 1-based diatonic degree at pitch level *pl*, given that
    *pl_a* sits on degree *deg_a* (each +1 pitch level == +1 degree)."""
    return ((deg_a - 1 + (pl - pl_a)) % 7) + 1


def _outward_offsets(limit: int) -> list[int]:
    """0, -1, +1, -2, +2, ... up to +/- *limit* -- nearest-first, with
    the descending side preferred at each tie for determinism."""
    out: list[int] = [0]
    for d in range(1, limit + 1):
        out.extend((-d, d))
    return out


def _snap_to_chord_tone(
    *,
    pl_lin: int,
    onset: Fraction,
    deg_a: int,
    pl_a: int,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> int:
    """Pitch level nearest *pl_lin* whose degree is a chord tone of the
    slot sounding at *onset* (a consonant segment boundary). Falls back
    to *pl_lin* when no chord tone lies within FIGURE_TILE_SNAP_MAX
    diatonic steps."""
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
    chord: frozenset[int] = chord_degrees_in_frame(
        slot=slot, frame_key=frame_key,
    )
    for off in _outward_offsets(FIGURE_TILE_SNAP_MAX):
        pl: int = pl_lin + off
        if _degree_of_pl(deg_a=deg_a, pl_a=pl_a, pl=pl) in chord:
            return pl
    return pl_lin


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
