"""Head-gesture choice for the melody core -- mined per-composer vocabulary.

``choose_head`` draws the phrase's opening motif from the MINED per-composer
gesture pools (``gestures/vocab/<composer>_gestures.yaml``), replacing the retired
hand-authored ``head_gestures.yaml``. Pools are unioned across
``MELODY_HEAD_COMPOSERS``; the draw prefers heads whose mined habitat matches the
piece mode (a minor piece opens from a minor-habitat head). Chromatic heads are
skipped -- the core walks diatonic positions, so a chromatic head would collapse
to a diatonic shadow; chromatic-head support is a later enhancement.

Called in the PLANNER (``PeriodicModel.build_sections``), where the seeded
``content_rng`` lives, so the executor stays RNG-free (A005). The empty pool
throws at source (L021: a degrading fallback is a sin); never enumerate.
"""

import typing
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import MELODY_HEAD_COMPOSERS, MELODY_HEAD_VOCAB_DIR
from common.domain import ResolvedBrief
from rng import RngSource
from subject_generator.gestures import GestureSeed

_TENTHS: int = 10  # a mined interval encodes diatonic_degree * 10 + accidental
# Reach budget (diatonic steps): the total span a head sweeps from its anchor. A
# head wider than this (e.g. an octave leap, span 7) cannot share the minuet
# register with the arch + contour + development transpose without overflowing the
# compass, and reads as a lurch in a dance tune. Excluding it is born-in-compass
# by gesture SELECTION (the gesture-filter reach budget), not a post-hoc fix.
_HEAD_REACH_CAP: int = 5
_pool_cache: dict[tuple[str, ...], list[GestureSeed]] = {}


def _is_chromatic(intervals_raw: list) -> bool:
    """True if any interval carries a chromatic accidental (a non-zero ones
    place) -- such a head loses its identity under diatonic reduction."""
    return any(int(iv) - round(int(iv) / _TENTHS) * _TENTHS != 0 for iv in intervals_raw)


def _reach(intervals: tuple[int, ...]) -> int:
    """The total diatonic span a head sweeps from its anchor: the running sum's
    range (highest minus lowest point). 0 for a head that never leaves the anchor."""
    prefix = hi = lo = 0
    for iv in intervals:
        prefix += iv
        hi = max(hi, prefix)
        lo = min(lo, prefix)
    return hi - lo


def _minor_affinity(habitat: object) -> float | None:
    """Fraction of the head's mined occurrences in minor sources (None when it
    has none). Defensive: the habitat is external (mined) YAML."""
    assert isinstance(habitat, dict), f"gesture habitat must be a mapping, got {habitat!r}"
    mode = habitat.get("mode")
    assert isinstance(mode, dict), f"gesture habitat.mode must be a mapping, got {mode!r}"
    minor = int(mode.get("minor", 0))
    major = int(mode.get("major", 0))
    total = minor + major
    return minor / total if total else None


def _seed(name: str, g: dict) -> GestureSeed:
    """One mined gesture -> a GestureSeed in the core's diatonic-degree space."""
    raw = g.get("intervals_raw")
    rhythm = g.get("rhythm")
    assert isinstance(raw, list) and raw, f"gesture {name!r}: intervals_raw must be a non-empty list"
    assert isinstance(rhythm, list) and rhythm, f"gesture {name!r}: rhythm must be a non-empty list"
    return GestureSeed(
        name=name,
        intervals=tuple(round(int(iv) / _TENTHS) for iv in raw),
        durations=tuple(Fraction(str(r)) for r in rhythm),
        minor_affinity=_minor_affinity(g.get("habitat")),
    )


def _load_pool(composers: tuple[str, ...]) -> list[GestureSeed]:
    """The unioned, diatonic-only mined head pool for *composers* (cached)."""
    if composers in _pool_cache:
        return _pool_cache[composers]
    seeds: list[GestureSeed] = []
    for c in composers:
        path: Path = MELODY_HEAD_VOCAB_DIR / f"{c}_gestures.yaml"
        assert path.exists(), (
            f"mined head vocab missing: {path} -- run the gesture miner and check "
            f"MELODY_HEAD_COMPOSERS"
        )
        raw = yaml.safe_load(path.read_text(encoding="ascii"))
        assert isinstance(raw, dict) and raw, f"{path}: must be a non-empty mapping of gestures"
        for name in sorted(raw):
            if _is_chromatic(raw[name].get("intervals_raw", [])):
                continue
            seed: GestureSeed = _seed(name, raw[name])
            if _reach(seed.intervals) <= _HEAD_REACH_CAP:
                seeds.append(seed)
    _pool_cache[composers] = seeds
    return seeds


class GestureVocab(typing.Protocol):
    """The mined head-gesture pool the melody core draws its opening motif from
    (Phase 3 service port). Injected into ``choose_head`` as a parameter
    defaulting to ``DEFAULT_GESTURE_VOCAB``; a test passes a ``FakeGestureVocab``
    built over a small known table. Fronts the module-global ``_pool_cache`` /
    YAML-reading ``_load_pool`` so the pure head choice no longer reaches a
    first-call file read (the isolation blocker, component_interfaces.md 4.2 A).

    ``head_seeds`` returns the unioned, diatonic-only, reach-capped seed pool
    for *composers* -- the exact contract ``_load_pool`` already honours. The
    port carries only the vocabulary provider; the mode-congruence draw stays in
    ``choose_head`` (it is pure planner logic, not a service boundary)."""

    def head_seeds(self, composers: tuple[str, ...]) -> list[GestureSeed]: ...


class _PoolGestureVocab:
    """The production ``GestureVocab``: delegates to ``_load_pool``, keeping the
    process-lifetime ``_pool_cache`` module-global behind it. Stateless (the
    cache it fronts is module-level), so one shared instance is safe -- the same
    pattern as ``NULL_TRACER``."""

    def head_seeds(self, composers: tuple[str, ...]) -> list[GestureSeed]:
        return _load_pool(composers)


# The shared production gesture vocab the melody core defaults to (stateless: it
# fronts the module-global _pool_cache, so one instance is safe to share).
DEFAULT_GESTURE_VOCAB: _PoolGestureVocab = _PoolGestureVocab()


def choose_head(
    *,
    brief: ResolvedBrief,
    span_bars: int,
    bl: Fraction,
    rng: RngSource,
    vocab: GestureVocab = DEFAULT_GESTURE_VOCAB,
) -> GestureSeed:
    """One mined head, preferring the piece's mode habitat. ``span_bars``/``bl``
    are reserved (the mined heads are budget-agnostic). ``vocab`` is the injected
    head-gesture pool provider; production defaults to ``DEFAULT_GESTURE_VOCAB``
    (fronts ``_load_pool``), a test injects a ``FakeGestureVocab``."""
    seeds: list[GestureSeed] = vocab.head_seeds(MELODY_HEAD_COMPOSERS)
    assert seeds, (
        f"mined head pool empty for {MELODY_HEAD_COMPOSERS} -- a vocab bug, not a "
        f"fallback (L021); mine more heads, never enumerate"
    )
    target_minor: bool = brief.mode == "minor"
    congruent: list[GestureSeed] = [
        s for s in seeds
        if s.minor_affinity is None or (s.minor_affinity >= 0.5) == target_minor
    ]
    pool: list[GestureSeed] = congruent or seeds
    return pool[rng.randrange(len(pool))]
