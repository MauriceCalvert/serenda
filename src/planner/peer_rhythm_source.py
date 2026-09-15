"""Where the peer-rhythm artefact lives, and the per-piece grammar stamped from it.

One accessor, so the path is written once and the table is parsed once per process
(`quality_source.py` is the pattern). The table is immutable; the per-piece draw is a single
density scalar, stamped onto every spun_dialogue span at plan time so the executor reads plain
data and never imports the planner (A009, `common.peer_grammar.PeerBarGrammar`).

**The path is the STAGED artefact, deliberately.** `tools/mine_peer_rhythm.py` writes
`data/mined/_corpus/`, and promotion into `data/grammars/device_schedule/` is a separate,
considered act that has not happened: the drawn peer has not been auditioned by ear (Phase C).
Until then the engine reads what was actually mined, exactly as `quality_source` does.
"""
from __future__ import annotations

import statistics
from dataclasses import replace
from pathlib import Path

from axis_draw.axis_streams import axis_rng
from common.constants_planner_axes import (
    SEED_AXIS_PEER_SALT, SEED_AXIS_PEER_SHAPE_SALT,
)
from common.domain import FigurationSpec
from common.peer_grammar import PeerBarGrammar
from planner.peer_rhythm_table import PeerRhythmTable, load_peer_rhythm_table

PEER_RHYTHM_TABLE_PATH: Path = (
    Path(__file__).resolve().parents[2]
    / "data" / "mined" / "_corpus" / "peer_rhythm.yaml"
)
# The family device_isa stamps on a moving-peer span (device_isa._SPUN). Only these spans read
# the peer grammar; every other span leaves it None and is byte-identical.
_DIALOGUE_FAMILY: str = "spun_dialogue"
_CACHE: dict[str, PeerRhythmTable] = {}


def peer_rhythm_table(*, path: Path = PEER_RHYTHM_TABLE_PATH) -> PeerRhythmTable:
    """The mined table, parsed and validated once per process."""
    key: str = str(path)
    if key not in _CACHE:
        _CACHE[key] = load_peer_rhythm_table(path=path)
    return _CACHE[key]


def profiled_metres(*, path: Path = PEER_RHYTHM_TABLE_PATH) -> frozenset[tuple[int, int]]:
    """The metres the corpus profiled a two-voice peer rhythm for -- the metres a spun_dialogue
    genre (prelude, prelude_arch, invention) can render in. A metre outside this set has too few
    two-voice corpus bars to measure (peer_rhythm.yaml's profiling floor), so `profile()` THROWS
    on it (L021: no authored articulation under the appearance of a measurement). The metre
    palette intersects with this so the seed never draws a metre the peer rhythm cannot serve --
    which is how 8/4 (35 corpus bars, below the floor) drops out on CORPUS grounds, not by hand."""
    return frozenset(
        (int(n), int(d))
        for m in peer_rhythm_table(path=path).profiles
        for n, d in [m.split("/")]
    )


def _position_scale(
    *, spans: list[FigurationSpec], shape: tuple[float, ...], total_bars: int,
) -> dict[int, float]:
    """The per-bar trajectory multiplier, keyed by 0-based bar index (`patterns`' own index).

    The shape is stretched over the bars the PEER GRAMMAR ACTUALLY RENDERS -- the dialogue spans
    -- and not over the whole piece. Stretching it over the piece was a measured fault
    (2026-08-15): a 19-bar prelude runs `D.trade b1-15, D.modulate b16-17, D.close b18-19`, so
    the shape's top bins landed on the cadence renderer's bars, where this grammar is never read.
    The best part of the trajectory was spent where it could not sound. A bar outside the
    dialogue body takes 1.0, which is inert: nothing reads its pattern.

    Position is by ORDINAL among the dialogue bars, not by bar number, so a body split across
    several spans is one continuous trajectory rather than one restarted per span."""
    body: list[int] = sorted({
        bar
        for sp in spans if sp.figure_family == _DIALOGUE_FAMILY
        for bar in range(sp.start_bar, sp.start_bar + sp.bars)
        if 1 <= bar <= total_bars
    })
    assert body, (
        "a piece with a spun_dialogue span has no dialogue bar in range; the spans disagree with "
        "total_bars, which means the planner stamped a grammar onto a body it did not plan")
    return {
        bar - 1: shape[i * len(shape) // len(body)]
        for i, bar in enumerate(body)
    }


def stamp_peer_grammar(
    *, spans: list[FigurationSpec], seed: int, metre: tuple[int, int], total_bars: int,
    handover: frozenset[int] = frozenset(), path: Path = PEER_RHYTHM_TABLE_PATH,
    lift_bars: frozenset[int] = frozenset(),
) -> list[FigurationSpec]:
    """Draw the piece's peer rhythm on its own salt and stamp it onto every spun_dialogue span
    (A005: drawn once in the planner, read by the executor).

    Two draws off the peer stream and one off its own. First the piece's DENSITY from the mined
    population (its overall busyness); the tilt `density / population-median` scales the
    per-slot rates so a denser draw attacks more and a sparser one less (the population's own
    median is the neutral point, so nothing here is an authored number). Separately its SHAPE
    from the rising sub-population -- a normalised trajectory averaging ~1, indexed by the bar's
    POSITION within the dialogue body. Then, PER BAR, an independent weighted coin per 16th
    slot -- attack it with
    probability `rate * tilt * shape[position]` -- so every bar's rhythm differs (the corpus's
    bar-to-bar variance) and the peer runs at the corpus's ABSOLUTE rate rather than a fixed
    fraction of the figure, which is what makes it CONTRAST a dense running figure instead of
    doubling it (operator ear 2026-08-14: the fraction-of-figure peer read as "one rhythm
    repeated ad nauseam").

    **The shape is what makes the piece have an arc (break-is-form, 2026-08-15).** The tilt is
    one scalar for the whole piece, so before this the peer was stationary BY CONSTRUCTION: it
    sat at Bach's opening density and stayed there for twenty bars. The mined curves say the
    intensification a through-composed spun piece needs is carried by the PEER filling in at a
    constant currency -- BWV 850 holds dead flat for seven eighths and then doubles, BWV 848
    lifts 2.25x over its last three eighths and SUSTAINS it -- not by the figure accelerating.
    Drawing a real movement's curve keeps that individuality: a stepped source stays a step,
    where the sub-population's mean would flatten every piece into the same gentle ramp.

    RISING is pinned rather than drawn across all four measured classes (operator ruling
    2026-08-15): the corpus mixture is 37% flat / 29% rising / 17% falling / 16% arch, and a
    motion prelude that comes out falling is not the genre. See `rising_shapes`.

    Every spun_dialogue genre gets this, which today means the invention as well as the
    prelude -- both are through-composed spun pieces on the shared device_schedule spine, and
    the mined population is corpus-wide (it includes the inventions), so a genre gate here
    would be a mode switch asserting a difference the measurement does not state. Both are
    ear-gated together.

    A piece with no moving-peer span acquires no grammar and touches no table -- so a genre
    that never dialogues is unaffected, and the profile lookup (which THROWS on an unprofiled
    metre) fires only when a piece actually needs the peer in that metre."""
    if not any(sp.figure_family == _DIALOGUE_FAMILY for sp in spans):
        return spans
    table: PeerRhythmTable = peer_rhythm_table(path=path)
    population = table.density_values()
    rng = axis_rng(seed=seed, salt=SEED_AXIS_PEER_SALT)
    density: float = rng.choice(population)
    tilt: float = density / statistics.median(population)
    # The shape rides its OWN stream, so the density draw above and the per-bar coins below are
    # byte-unchanged by its arrival -- without that, adding the shape re-rolls every bar and its
    # effect cannot be told from reseeding noise (measured, 2026-08-15).
    shape: tuple[float, ...] = axis_rng(
        seed=seed, salt=SEED_AXIS_PEER_SHAPE_SALT).choice(table.rising_shapes())
    rates = table.profile(metre=f"{metre[0]}/{metre[1]}").rates
    bars: int = max(0, total_bars)
    scale: dict[int, float] = _position_scale(spans=spans, shape=shape, total_bars=bars)
    patterns: tuple[tuple[int, ...], ...] = tuple(
        tuple(
            i for i, rate in enumerate(rates)
            if rng.random() < min(1.0, rate * tilt * scale.get(b, 1.0))
        )
        for b in range(bars)
    )
    # The break plan's SEAM (prelude_break_plan.md A4): over `lift_bars` (1-based, the last bars of
    # the body) the peer's drawn slot set is raised to EVERY slot -- the figure's onset cap, which
    # `spun_peer.peer_onsets_in_bar` still enforces -- so the bass doubles its onsets into the close
    # as BWV 850's does (64:16 -> 64:32). Applied after the draw, so the stream is byte-identical
    # and an empty set leaves every pattern untouched.
    patterns = tuple(tuple(range(len(rates))) if (b + 1) in lift_bars else p
                     for b, p in enumerate(patterns))
    grammar = PeerBarGrammar(patterns=patterns, rates=rates, handover_bars=handover)
    return [
        replace(sp, peer_grammar=grammar) if sp.figure_family == _DIALOGUE_FAMILY else sp
        for sp in spans
    ]
