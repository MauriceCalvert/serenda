"""Diminution-figure selection for episode knot gaps (v1_4 Phase F).

Wires the Quantz/CPE Bach vocabulary (data/figuration) into the
episode solver as reward-shaped path templates (OD-1 route A): for
each gap between consecutive skeleton knots, the figure whose span
equals the knot interval and whose length fits the gap exactly is
selected by attribute filters and deterministic ranking; its degree
path becomes per-position pitch-level targets the solver is rewarded
for following. Counterpoint costs still price every note — a figure
never overrides dissonance treatment, parallels or spacing.

Filters line up with the v1.2 machinery:
- minor_safe against the episode frame's mode;
- requires_leading_tone against the HarmonicGrid slot's declared
  raises (the OD-1/B2 warrant);
- cadential_safe against the phrase position (the solver's
  cadence_onset zone);
- max_density against the repetition's rhythm-transform class (the
  tension curve selects the transform — v1_1 item 3a — so density
  follows tension transitively).

The bass table (bass_diminutions.yaml, M6) serves the lower voice:
its figures carry fixed durations, which rank a figure up when they
match the gap's grid durations exactly (the motor patterns land on
the grids the transforms actually emit).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid
from planner.harmonic_planner import slot_at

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
        """True when every internal move is a step or a third — the
        passing-motion shapes the leap census wants. Arpeggiated and
        broken figures rank below these (the vocabulary exists to
        fill leaps with steps, not to add more leaps)."""
        return all(
            abs(b - a) <= 2
            for a, b in zip(self.degrees, self.degrees[1:])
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
) -> tuple[list[int | None], list[str]]:
    """Per-grid-position figure targets (None = no figure) + names.

    For each consecutive knot pair with free positions between, a
    figure fitting the gap exactly is drawn from the best-ranked
    equivalence class, weighted by the table's historical-frequency
    weights via a stable hash of the gap's coordinates — "style is
    the distribution of figures, not their legality" (Andante
    figuration.md): an argmax played the same figure for the same
    interval forever. *recent* is the voice's selection history from
    earlier repetitions; the Rule of Three blocks a third consecutive
    statement of the same figure. Fully deterministic per piece.
    """
    assert density_pref in _DENSITY_RANK, f"density_pref {density_pref!r}"
    n: int = len(grid.positions)
    targets: list[int | None] = [None] * n
    names: list[str] = []

    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(grid.positions)
    }
    placed: list[EpisodeKnot] = sorted(
        (k for k in knots if k.onset in onset_to_idx),
        key=lambda k: k.onset,
    )
    tables: list[dict[int, tuple[Figure, ...]]] = (
        [load_bass_figures(), load_melodic_figures()] if bass
        else [load_melodic_figures()]
    )

    for k_a, k_b in zip(placed, placed[1:]):
        a: int = onset_to_idx[k_a.onset]
        b: int = onset_to_idx[k_b.onset]
        gap_len: int = b - a + 1
        if gap_len < 3:
            continue  # no free positions to shape
        delta: int = k_b.pitch_level - k_a.pitch_level

        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=k_a.onset)
        slot_raised: bool = bool(slot.raised_natural_pcs)
        phrase_frac: float = phrase_start + (
            (phrase_end - phrase_start) * (a / max(n - 1, 1))
        )
        in_cadence_zone: bool = phrase_frac >= cadence_onset
        gap_durs: tuple[Fraction, ...] = tuple(
            d for _o, d in grid.positions[a:b + 1]
        )

        ranked: list[tuple[tuple[int, int, int], Figure]] = []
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
                tier: tuple[int, int, int] = (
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
            continue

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
                        f"{k_a.onset}|{delta}|{k_a.pitch_level}"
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
            best_tier: tuple[int, int, int] = min(t for t, _f in ranked)
            chosen = sorted(
                (f for t, f in ranked if t == best_tier),
                key=lambda f: f.name,
            )[0]

        for i in range(1, len(chosen.degrees) - 1):
            targets[a + i] = k_a.pitch_level + chosen.degrees[i]
        names.append(chosen.name)

    return targets, names
