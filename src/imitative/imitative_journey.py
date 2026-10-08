"""The invention's development key-journey, drawn from the corpus-mined per-mode dwell.

Replaces the hardcoded `development_journey_{mode}` genre lists (retired from
`data/genres/invention.yaml`) with a dwell-weighted draw over the alphabet mined from the
15 two-part inventions (`tools/mine_invention_journey.py` ->
`data/mined/inventions/invention_journey.yaml`). Design + measurement:
`docs/Tier3_Design/harmonic_grammar_campaign.md` (invention journey calibration).

Only the ALPHABET changes -- WHICH key areas the development visits, at the corpus rate. The
bar-placement shape (`key_planner_journey_shape`; the slice's measured station shares since
ruling (b), passed in as `shape`) and the 0.44 opposite-mode guard (`journey_mode_balance`) are
enforced here under the SAME shape the executor places the piece by; this module composes a route
and hands the guard the final say. The retired lists mis-served the minor mode in particular: `iv`
appeared in 1 of 15 movements yet `VII` (the natural bVII, 31 bars) and the relative major `III`
(22 bars) were under-served -- `III` a mere seed-lottery. The mined draw restores them at rate.

How the draw stays honest:
  * the alphabet is the mined non-tonic tokens the resolver can realise (`ROMAN_OFFSETS`); a
    mined area outside it (e.g. a major supertonic 'II') is dropped, not faked;
  * every development route of the corpus-typical length -- and one shorter, for seed variety --
    is enumerated, KEPT only if the mode-balance guard admits it, and seed-picked weighted by its
    tokens' dwell (geometric mean, so length is not penalised);
  * a route's ORDER is its dwell rank, highest first -- except for the woven (three-line) genres, whose order is
    the one Bach's key-area transitions attest (`imitative_journey_order`; plan_fidelity_spec.md S30: no iii -> v,
    no V -> IV), a set with no attested order being no route;
  * A005: seeded, deterministic per (seed, salt);
  * L030 no-fallback: if the mined alphabet admits no guard-passing route, throw -- never degrade.
"""
from __future__ import annotations

import itertools
import math
import random
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import MINED_DIR
from planner.journey_mode_balance import keeps_home_mode_dominant
from planner.key_planner_journey_shape import HISTORICAL_SHAPE, JourneyShape
from planner.key_journey_resolver import ROMAN_OFFSETS
from imitative.imitative_journey_order import Transitions, attested_order

INVENTION_JOURNEY_PATH: Path = (
    MINED_DIR / "inventions" / "invention_journey.yaml"
)
# The corpus-typical development length: the retired genre lists were 3 areas, and the mined
# itineraries collapse to ~2-3 non-tonic areas. The draw enumerates this length and one shorter,
# which is where the seed variety (formerly draw_mode_balanced_route's subset step) now lives.
_ROUTE_LEN: int = 3
# Probability of the FULL (route_len) route vs the one-shorter route. Length is out of scope for
# this calibration, so this PRESERVES the retired draw_mode_balanced_route split, where the full
# route was one admissible variant among ~3-4 (so ~25-33% full). Length variety is kept; token
# selection WITHIN each length is dwell-weighted, but the length split is not left to fall out of
# the raw product-of-dwell -- that conflates "rare tokens" with "longer route" and collapses the
# journey to two areas. It is a length prior, NOT a dramaturgy: placement stays in journey_shape.
_LONG_ROUTE_PROB: float = 0.30
# The route LENGTHS a draw enumerates, and the length prior each one carries. The corpus-typical
# pair is every subject's the genre draws for itself; a LONG subject (an imported song phrase,
# `brief_resolver_subject_length.is_long_subject`) walks ONE development key (operator 2026-10-05,
# "shorter journey instead"; long_subject_invention_form.md S7.3), so its single length carries all
# the mass.
ROUTE_LENGTHS: tuple[int, ...] = (_ROUTE_LEN, _ROUTE_LEN - 1)
LONG_SUBJECT_ROUTE_LENGTHS: tuple[int, ...] = (1,)
_LENGTH_PRIOR: dict[int, float] = {
    _ROUTE_LEN: _LONG_ROUTE_PROB, _ROUTE_LEN - 1: 1.0 - _LONG_ROUTE_PROB, 1: 1.0,
}
_MODES: tuple[str, ...] = ("major", "minor")
_TONIC_DEGREE_OFFSET: int = 0   # ROMAN_OFFSETS semitone 0 == the home degree (I / i)


def load_invention_dwell(path: Path) -> dict[str, dict[str, float]]:
    """Parse `invention_journey.yaml` into `{mode -> {token -> dwell share}}`. Defensive: the
    mined YAML is treated as untrusted, and any structural fault throws with the regen command."""
    assert path.exists(), (
        f"invention journey vocabulary not found: {path} -- run "
        f"tools/mine_invention_journey.py --slice inventions")
    with path.open(encoding="ascii") as handle:
        data: object = yaml.safe_load(handle)
    assert isinstance(data, dict), f"{path}: top level must be a mapping"
    raw: object = data.get("key_area_dwell")
    assert isinstance(raw, dict), f"{path}: key_area_dwell must be a mapping of mode -> tokens"
    out: dict[str, dict[str, float]] = {}
    for mode in _MODES:
        block: object = raw.get(mode)
        assert isinstance(block, dict) and block, (
            f"{path}: key_area_dwell.{mode} missing or empty (need {list(_MODES)})")
        modemap: dict[str, float] = {}
        for token, row in block.items():
            assert isinstance(row, dict) and "share" in row, (
                f"{path}: key_area_dwell.{mode}.{token} must carry a `share`")
            share: object = row["share"]
            assert isinstance(share, (int, float)) and 0.0 <= float(share) <= 1.0, (
                f"{path}: key_area_dwell.{mode}.{token}.share = {share!r}, not a fraction")
            modemap[str(token)] = float(share)
        out[mode] = modemap
    return out


@lru_cache(maxsize=1)
def invention_dwell() -> dict[str, dict[str, float]]:
    """The mined per-mode dwell, loaded once. Cached: the file is read at first compose only."""
    return load_invention_dwell(INVENTION_JOURNEY_PATH)


def _resolvable_alphabet(*, dwell_mode: dict[str, float]) -> dict[str, float]:
    """The mined tokens the route can realise: in `ROMAN_OFFSETS` and NOT the home degree.
    A token the resolver cannot express (e.g. 'II') is dropped -- honesty over a faked area."""
    return {
        token: share
        for token, share in dwell_mode.items()
        if token in ROMAN_OFFSETS and ROMAN_OFFSETS[token][0] != _TONIC_DEGREE_OFFSET
    }


def _weighted_pick(
    *, candidates: list[tuple[float, list[str]]], seed: int,
) -> list[str]:
    """Deterministically pick one `(weight, journey)` proportional to weight. `candidates` is a
    fixed-order list, so the pick is a pure function of `seed`."""
    assert candidates, "weighted pick over an empty candidate set"
    total: float = sum(weight for weight, _journey in candidates)
    assert total > 0.0, "candidate weights sum to zero"
    threshold: float = random.Random(seed).random() * total
    running: float = 0.0
    for weight, journey in candidates:
        running += weight
        if threshold <= running:
            return journey
    return candidates[-1][1]   # float round-off guard: threshold == total lands here


def draw_route(
    *,
    dwell: dict[str, dict[str, float]],
    home_mode: str,
    exposition_labels: list[str],
    tonic: str,
    seed: int,
    salt: int,
    route_lengths: tuple[int, ...] = ROUTE_LENGTHS,
    shape: JourneyShape = HISTORICAL_SHAPE,
    transitions: Transitions | None = None,
    exclude: frozenset[str] = frozenset(),
) -> list[str]:
    """The full Roman-numeral journey `exposition + development + closing tonic`, its development
    areas dwell-weighted-drawn from the mined alphabet and its home mode kept dominant.

    Enumerates every development route of each length in `route_lengths` (distinct non-tonic
    areas), keeps only those the guard admits, and seed-picks one weighted by the geometric mean
    of its tokens' dwell. Throws (L030) if the mined alphabet admits no guard-passing route.
    `shape` is the placement the executor will give the journey, so the guard measures the bars
    the piece will actually spend in each mode. `transitions` (the woven genres', S30): each drawn set is ordered by
    Bach's key-area transitions instead of by dwell rank, and a set no order of which they attest is no route
    (`imitative_journey_order.attested_order`); None keeps the dwell order (every two-line genre). `exclude`: areas no
    development may visit (a one-key development that must leave the exposition's dominant, toccata_implement.md
    S4e)."""
    assert home_mode in _MODES, f"home_mode must be one of {_MODES}; got {home_mode!r}"
    assert route_lengths and all(size in _LENGTH_PRIOR for size in route_lengths), (
        f"route lengths {route_lengths} must each carry a length prior {sorted(_LENGTH_PRIOR)}")
    alphabet: dict[str, float] = {t: w for t, w in _resolvable_alphabet(dwell_mode=dwell[home_mode]).items()
                                  if t not in exclude}
    assert len(alphabet) >= max(route_lengths), (
        f"mined {home_mode} alphabet has {len(alphabet)} resolvable non-tonic areas, "
        f"fewer than the route length {max(route_lengths)}: {sorted(alphabet)}")
    tokens: list[str] = sorted(alphabet)          # deterministic enumeration order
    by_size: dict[int, list[tuple[float, list[str]]]] = {}
    for size in route_lengths:
        # Within one length, weight each admissible route by the PRODUCT of its tokens' dwell:
        # the weighted-sampling-without-replacement joint probability restricted to guard-passing
        # routes, so a route with a corpus-rare area (e.g. iv, 0.015) is rare in kind rather than
        # surviving as a cheap same-mode anchor.
        admissible: list[tuple[float, list[str]]] = []
        for combo in itertools.combinations(tokens, size):
            development: list[str] | None = sorted(combo, key=lambda t: alphabet[t], reverse=True)
            if transitions is not None:
                development = attested_order(areas=development, before=exposition_labels[-1], tonic=tonic,
                                             table=transitions)
            if development is None:
                continue
            journey: list[str] = list(exposition_labels) + development + [tonic]
            if keeps_home_mode_dominant(
                    journey_labels=journey, home_mode=home_mode, shape=shape):
                admissible.append((math.prod(alphabet[t] for t in combo), journey))
        if admissible:
            by_size[size] = admissible
    assert by_size, (
        f"the mined {home_mode} invention alphabet admits no route that keeps the home mode "
        f"dominant (opposite-mode bars <= 0.44): {alphabet}")
    return _weighted_pick(candidates=_blend_by_length(by_size=by_size), seed=seed + salt)


def _blend_by_length(
    *, by_size: dict[int, list[tuple[float, list[str]]]],
) -> list[tuple[float, list[str]]]:
    """Blend the length classes to their `_LENGTH_PRIOR` (the corpus-typical pair keeps the retired
    full-or-one-shorter split), keeping the dwell-weighted token selection WITHIN each length. The
    prior is renormalised over whichever lengths actually have an admissible route."""
    prior: dict[int, float] = _LENGTH_PRIOR
    prior_mass: float = sum(prior[size] for size in by_size)
    out: list[tuple[float, list[str]]] = []
    for size, admissible in by_size.items():
        inner_total: float = sum(weight for weight, _journey in admissible)
        for weight, journey in admissible:
            out.append((prior[size] / prior_mass * weight / inner_total, journey))
    return out
