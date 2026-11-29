"""Where the peer-rhythm artefact lives, and the per-piece grammar stamped from it.

One accessor, so the path is written once and the table is parsed once per process
(`quality_source.py` is the pattern). The table is immutable; the per-piece draw is a single
density scalar, stamped onto every spun_dialogue span at plan time so the executor reads plain
data and never imports the planner (A009, `common.peer_grammar.PeerBarGrammar`).

`serves_figure` is the one gate a figure's draw consults before a dialogue piece runs in a currency:
the operator refuses a (figure currency, metre) the draw must never compose -- 8ths in 3/8, ruled
2026-09-23 after prelude 15 (peer_rhythm_grammar.md S6); a one-bar relief breath is exempt. The peer's rates themselves stay keyed by the
metre alone (the same day's split ruling): the artefact's per-currency profiles are measured and
not drawn from.

**The path is the STAGED artefact, deliberately.** `tools/research/mine_peer_rhythm.py` writes
`data/mined/_corpus/`, and promotion into `data/grammars/device_schedule/` is a separate,
considered act that has not happened: the drawn peer has not been auditioned by ear (Phase C).
Until then the engine reads what was actually mined, exactly as `quality_source` does.
"""
from __future__ import annotations
from common.constants import MINED_DIR

import statistics
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from axis_draw.axis_streams import axis_rng
from common.constants_planner_axes import (
    SEED_AXIS_PEER_SALT, SEED_AXIS_PEER_SHAPE_SALT, SEED_AXIS_PEER_UNIT_SALT,
)
from common.constants import FIGURE_FAMILY_DIALOGUE
from common.domain import FigurationSpec, GestureCell
from common.figure_currency import cell_currency
from common.peer_grammar import PeerBarGrammar
from planner.peer_restate_table import load_peer_restate
from planner.peer_rhythm_table import PeerRhythmTable, load_peer_rhythm_table
from realizer.spun_peer_grid import grid_levels
from theory.metre import beat_length
from theory.metre_beats import subdivision_length

PEER_RHYTHM_TABLE_PATH: Path = (
    MINED_DIR / "_corpus" / "peer_rhythm.yaml"
)
# The peer's bar-to-bar restatement population (his Q2 ruling, 2026-10-02), mined beside the table above.
PEER_RESTATE_PATH: Path = MINED_DIR / "_corpus" / "peer_restate.yaml"
# The operator's rulings on which (figure currency, metre) a dialogue piece may never compose --
# authored, not mined, so it lives among the shared grammars rather than beside the regenerable
# artefact (a re-mine must not be able to drop a ruling).
PEER_RHYTHM_REFUSALS_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "peer_rhythm_refusals.yaml"
)
# The family device_isa stamps on a moving-peer span (device_isa._SPUN). Only these spans read
# the peer grammar; every other span leaves it None and is byte-identical.
_DIALOGUE_FAMILY: str = FIGURE_FAMILY_DIALOGUE
_CACHE: dict[str, PeerRhythmTable] = {}
_RESTATE_CACHE: dict[str, tuple[float, ...]] = {}


def peer_restate_rates(*, path: Path = PEER_RESTATE_PATH) -> tuple[float, ...]:
    """The mined restatement population, parsed and validated once per process."""
    if str(path) not in _RESTATE_CACHE:
        _RESTATE_CACHE[str(path)] = load_peer_restate(path=path)
    return _RESTATE_CACHE[str(path)]


def peer_rhythm_table(
    *, path: Path = PEER_RHYTHM_TABLE_PATH, refusals: Path = PEER_RHYTHM_REFUSALS_PATH,
) -> PeerRhythmTable:
    """The mined table with its ruled refusals, parsed and validated once per process."""
    key: str = f"{path}|{refusals}"
    if key not in _CACHE:
        _CACHE[key] = load_peer_rhythm_table(path=path, refusals=refusals)
    return _CACHE[key]


def profiled_metres(*, path: Path = PEER_RHYTHM_TABLE_PATH) -> frozenset[tuple[int, int]]:
    """The metres the corpus profiled a two-voice peer rhythm for -- the metres a spun_dialogue
    piece (the prelude's two Forms) can render in. A metre outside this set has too few
    two-voice corpus bars to measure (peer_rhythm.yaml's profiling floor), so `profile()` THROWS
    on it (L021: no authored articulation under the appearance of a measurement). The metre
    palette intersects with this so the seed never draws a metre the peer rhythm cannot serve --
    which is how 8/4 (35 corpus bars, below the floor) drops out on CORPUS grounds, not by hand."""
    return frozenset(
        (int(n), int(d))
        for m in peer_rhythm_table(path=path).profiles
        for n, d in [m.split("/")]
    )


def serves_figure(
    *, spans: list[FigurationSpec], metre: tuple[int, int], currency: str,
    path: Path = PEER_RHYTHM_TABLE_PATH,
) -> bool:
    """Whether a figure running in `currency` may be spun over `spans` in `metre`: always, where no
    span is a moving-peer dialogue (nothing draws a peer against it); otherwise unless an operator
    ruling refuses the pair (`PeerRhythmTable.serves`). A gate shaped like the metre palette's, but its
    entries are rulings, not the profiling floor: 8ths in 3/8 hold exactly 100 two-voice bars and are
    refused because prelude 15's peer struck with its 8th figure in 15 of 29 bars.

    It governs the figure a span is SEATED with -- its cell and its augmented liquidation. A one-bar
    relief breath (`relief_schedule`) is exempt by the same day's ruling: the fault the ear named was
    sustained lockstep, and a single breath bar is not that."""
    if not any(sp.figure_family == _DIALOGUE_FAMILY for sp in spans):
        return True
    return peer_rhythm_table(path=path).serves(metre=f"{metre[0]}/{metre[1]}", currency=currency)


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


def rate_metre(*, metre: tuple[int, int], cell: GestureCell, table: PeerRhythmTable) -> str:
    """The metre whose peer RATES a dialogue span reads (prelude_voices.md S14): its own, unless the peer's grid reads
    finer levels off the figure (`spun_peer_grid.grid_levels`) -- then the profiled metre of the same bar length whose
    NOTATED levels those are. A 2/2 at 16ths is held to the crotchet beat and the 8th subdivision, so it reads 4/4's
    rates (the same sixteen slots); read by its barring it took the alla breve's, measured where the minim moves fast,
    and its second voice sounded 4.4 notes a bar under a figure of twelve (arch Dm/1003, "too placid")."""
    own: str = f"{metre[0]}/{metre[1]}"
    notated: tuple[Fraction, Fraction] = (beat_length(metre=metre), subdivision_length(metre=metre))
    unit: Fraction = Counter(cell.durations).most_common(1)[0][0]
    levels: tuple[Fraction, Fraction] = grid_levels(beat=notated[0], sub=notated[1], unit=unit)
    if levels == notated:
        return own
    bar: Fraction = Fraction(metre[0], metre[1])
    for key in sorted(table.currency_profiles.get(cell_currency(cell), {})):
        n, d = (int(x) for x in key.split("/"))
        if Fraction(n, d) == bar and (beat_length(metre=(n, d)), subdivision_length(metre=(n, d))) == levels:
            return key
    return own


def _assert_served(*, span: FigurationSpec, metre: tuple[int, int], path: Path) -> None:
    """A dialogue span whose figure the refusal gate should have stopped is a caller that skipped
    `serves_figure` -- a throw naming the ruling, never a peer drawn against a refused figure."""
    if span.figure_family != _DIALOGUE_FAMILY:
        return
    assert span.spun_cell is not None, (
        f"the spun_dialogue span at bar {span.start_bar} carries no spun_cell; stamp the peer after "
        f"the cell is seated")
    currency: str = cell_currency(span.spun_cell)
    assert serves_figure(spans=[span], metre=metre, currency=currency, path=path), (
        f"the spun_dialogue span at bar {span.start_bar} runs its figure in {currency} in "
        f"{metre[0]}/{metre[1]}, which an operator ruling REFUSES "
        f"(data/grammars/peer_rhythm_refusals.yaml); the cell draw must gate on serves_figure")


def stamp_peer_grammar(
    *, spans: list[FigurationSpec], seed: int, metre: tuple[int, int], total_bars: int,
    handover: frozenset[int] = frozenset(), path: Path = PEER_RHYTHM_TABLE_PATH,
    lift_bars: frozenset[int] = frozenset(), restate_path: Path = PEER_RESTATE_PATH,
    floor_level: bool = False,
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
    probability `rate * tilt * shape[position]` -- so the peer runs at the corpus's ABSOLUTE rate
    rather than a fixed fraction of the figure, which is what makes it CONTRAST a dense running
    figure instead of doubling it (operator ear 2026-08-14: the fraction-of-figure peer read as
    "one rhythm repeated ad nauseam").

    **A rhythmic unit per span (his Q2 ruling, 2026-10-02, replacing 2026-08-14's every-bar
    draw).** Bob heard the every-bar draw as a support that "changes rhythm almost every bar with
    no motif behind it"; Bach's slower voice restates its previous bar's rhythm (.431 of bars in
    the 15 keyboard preludes, .227 ours). Off its own salt the piece draws ONE movement's measured
    restatement rate from the mined population (`peer_restate_rates`: a movement's share of bars
    repeating the bar before, median .256) and uses it as the chance that each later bar of a
    dialogue span restates the span's FIRST bar's draw -- a different quantity, whose surface
    previous-bar repeat on our 1-4-bar spans lands near the drawn rate (q2 design S10). A one-bar
    span (the figure trading hands every bar) keeps its own draw. The density, shape and slot
    coins are byte-identical; a restated bar copies its first bar's draw, so the shape reaches it
    through that bar only.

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

    Every spun_dialogue piece gets this, which today means the prelude's two Forms (the device walk
    and the arch). The invention plans under the imitative Form and carries no FigurationSpec at
    all (measured 2026-09-23 over 105 invention plans), so it never reads this; the mined
    population is still corpus-wide, the inventions included, because a genre gate would assert a
    difference the measurement does not state.

    **The rates are the span's FIGURE CURRENCY's in the metre** (peer_rhythm_grammar.md S6, ruling 2
    of 2026-09-23, its condition met by stage M1w). Bach's peer against an 8th figure keeps to the
    beats and thins the 8ths between; the keyed draw was parked because "a sparser peer holds its
    notes across figure onsets its pitch was never checked against" (prelude 24's eight clashes).
    M1w's solve checks every held note -- a skeleton note is a chord tone, no note rubs a figure note
    under its sustain, and L keeps c2 relative to G (`planner.spun_line_tiers`) -- so each span's
    thresholds are its currency's profile (`PeerRhythmTable.currency_profile`), drawn on today's one
    coin per (bar, slot): the stream is unchanged, only the thresholds move. A span the refusal gate
    should have stopped THROWS here, never draws.

    A piece with no moving-peer span acquires no grammar and touches no table -- so a genre
    that never dialogues is unaffected, and the profile lookup (which THROWS on an unprofiled
    metre) fires only when a piece actually needs the peer in that metre."""
    if not any(sp.figure_family == _DIALOGUE_FAMILY for sp in spans):
        return spans
    for sp in spans:
        _assert_served(span=sp, metre=metre, path=path)
    table: PeerRhythmTable = peer_rhythm_table(path=path)
    population = table.density_values()
    rng = axis_rng(seed=seed, salt=SEED_AXIS_PEER_SALT)
    density: float = rng.choice(population)
    # The shape rides its OWN stream, so the density draw above and the per-bar coins below are
    # byte-unchanged by its arrival -- without that, adding the shape re-rolls every bar and its
    # effect cannot be told from reseeding noise (measured, 2026-08-15). Drawn WITH its movement's level (the same
    # index `rising_shapes` would give); *floor_level* (the arch, prelude_voices.md S14) sounds the shape at no less
    # than that level, so a low draw still develops as its Bach source does.
    shape, source_level = axis_rng(seed=seed, salt=SEED_AXIS_PEER_SHAPE_SALT).choice(table.rising_curves())
    tilt: float = (max(density, source_level) if floor_level else density) / statistics.median(population)
    metre_key: str = f"{metre[0]}/{metre[1]}"
    pooled = table.profile(metre=metre_key).rates
    bars: int = max(0, total_bars)
    scale: dict[int, float] = _position_scale(spans=spans, shape=shape, total_bars=bars)
    # One coin per (bar, slot), today's stream in today's order: only each span's THRESHOLDS are its own.
    coins: tuple[tuple[float, ...], ...] = tuple(tuple(rng.random() for _r in pooled) for _b in range(bars))
    # The RHYTHMIC UNIT (his Q2 ruling, 2026-10-02) on its own stream: the piece's restatement rate drawn from the
    # mined population, then one restate coin per piece bar in bar order, before any span reads them.
    unit_rng = axis_rng(seed=seed, salt=SEED_AXIS_PEER_UNIT_SALT)
    restate: float = unit_rng.choice(peer_restate_rates(path=restate_path))
    unit_coins: tuple[float, ...] = tuple(unit_rng.random() for _b in range(bars))
    return [
        replace(sp, peer_grammar=_span_grammar(
            rates=table.currency_profile(metre=rate_metre(metre=metre, cell=sp.spun_cell, table=table),
                                         currency=cell_currency(sp.spun_cell)).rates,
            coins=coins, tilt=tilt, scale=scale, handover=handover, lift_bars=lift_bars,
            unit_bar=sp.start_bar, restating=_restating(span=sp, coins=unit_coins, rate=restate)))
        if sp.figure_family == _DIALOGUE_FAMILY else sp
        for sp in spans
    ]


def _restating(*, span: FigurationSpec, coins: tuple[float, ...], rate: float) -> frozenset[int]:
    """The span's later bars (1-based) whose restate coin falls under *rate*."""
    assert span.start_bar >= 1 and span.start_bar + span.bars - 1 <= len(coins), (
        f"the dialogue span at bars {span.start_bar}-{span.start_bar + span.bars - 1} lies outside the piece's "
        f"{len(coins)} drawn bars: total_bars disagrees with the spans the planner stamped")
    return frozenset(b for b in range(span.start_bar + 1, span.start_bar + span.bars) if coins[b - 1] < rate)


def _span_grammar(*, rates: tuple[float, ...], coins: tuple[tuple[float, ...], ...], tilt: float,
                  scale: dict[int, float], handover: frozenset[int], lift_bars: frozenset[int], unit_bar: int,
                  restating: frozenset[int]) -> PeerBarGrammar:
    """One dialogue span's grammar: a slot is struck where its bar's coin falls under the span's own rate (its
    figure currency's, stage M1w) times the piece's tilt and shape.

    The RHYTHMIC UNIT (his Q2 ruling, 2026-10-02, replacing 2026-08-14's every-bar draw): each bar of `restating`
    (1-based, later bars of the span) restates the span's FIRST bar's draw (`unit_bar`), as Bach's slower voice keeps
    its rhythm; every other bar keeps its own draw. The unit is the first bar's draw BEFORE the lift.

    The break plan's SEAM (prelude_break_plan.md A4): over `lift_bars` (1-based, the last bars of the body) the
    peer's drawn slot set is raised to EVERY slot -- the figure's onset cap, which `spun_peer.peer_onsets_in_bar` still
    enforces -- so the bass doubles its onsets into the close as BWV 850's does (64:16 -> 64:32). Applied LAST, after
    the draw and the unit, so the stream is byte-identical and an empty set leaves every pattern untouched."""
    assert all(len(row) == len(rates) for row in coins), (
        f"the currency profile has {len(rates)} slots but the metre's pooled profile drew "
        f"{len(coins[0]) if coins else 0} coins a bar: the artefact's profiles disagree on the slot grid -- re-mine")
    assert all(unit_bar < b <= len(coins) for b in restating), (
        f"restating bars {sorted(restating)} must follow the span's unit bar {unit_bar} inside the piece's "
        f"{len(coins)} drawn bars: a span restates its own first bar, never an earlier or a missing one")
    drawn: tuple[tuple[int, ...], ...] = tuple(
        tuple(i for i, rate in enumerate(rates) if row[i] < min(1.0, rate * tilt * scale.get(b, 1.0)))
        for b, row in enumerate(coins))
    patterns: tuple[tuple[int, ...], ...] = tuple(
        tuple(range(len(rates))) if (b + 1) in lift_bars else drawn[unit_bar - 1] if (b + 1) in restating else own
        for b, own in enumerate(drawn))
    return PeerBarGrammar(patterns=patterns, rates=tuple(rates), handover_bars=handover)
