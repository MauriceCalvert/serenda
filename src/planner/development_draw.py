"""THE CONDITIONED DRAW of the development: six conditions, three streams (W1 layout settle, LS2).

A draw is accepted only when all six hold, each a property of the DRAW rather than a repair of it:

  1. the walk carries a GROUND block -- the imitative fabric, which the grammar does not guarantee;
  2. an exhibition reserves its exchange panels before drawing their sequence directions;
  3. the key areas SEAT its panels (`development_spread`: the corpus caps and the divisor rule);
  4. every key area HOLDS its slice at the drawn spans, the far point's with the pile the ledger
     owes there (`development_tiler.lay_out`, the fit check);
  5. the plan's whole entry list carries no W1 run of equal gaps above Bach's own bound (THE
     RULER, `development_ruler`). The paper model showed the settle's own draws, left
     unconditioned, still coincide into a run of 3 or more in 4 of 21 inventions -- lumpy per-work
     link populations against panels that are 4 bars long at a 1-bar subject 81 % of the time --
     so a test alone would fail on real seeds and ship a clock Bob would hear;
  6. it seats every TRAVELLING stretto -- the ones past Bach's pile size, exhibited on entries in
     other keys (operator ruling 2026-09-28; `development_travel.travel_hosts`). Vacuous for a
     ledger whose pile holds everything it owes, which is nearly every subject.

Each attempt draws, in order: the WALK (stream `SEED_FORM_WALK_SALT`, 457), the two walk
conditions, the PANEL SPANS (`SEED_FORM_SPAN_SALT`, 479, only for a walk that passed them), the
caps and the layout, the PILE (its own salted draw, #0505), the CELLS (the one link stream,
`SEED_FORM_LINK_SALT`, 461, whose members are drawn once BEFORE the loop and whose links every
attempt continues) and the ruler. Every stream is one per piece, continued across attempts, so the
accepted draw is a function of the seed alone (A005). After `WALK_ATTEMPTS_MAX` the draw refuses,
naming what the key areas could not seat -- never a shortened block or a relaxed bound (L021).
"""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants import (
    MIN_EPISODE_BARS,
    SEED_FORM_LINK_SALT,
    SEED_FORM_SPAN_SALT,
    SEED_FORM_WALK_SALT,
)
from common.domain import EXCHANGE_DEVICES, ExhibitionLedger, GROUND_DEVICES, ResolvedBrief
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from planner.development_cells import TradeCell, pile_size_for
from planner.development_exchange import exchange_panel_lengths, exchange_walk
from planner.development_grammar import bars_of_grammar, development_grammar
from planner.development_ground import realise
from planner.development_links import LinkDraw, draw_links
from planner.development_panels import PanelCorpus, draw_panel_bars, load_panel_corpus
from planner.development_ruler import bach_bound, equal_gap_run, forced_gaps, pile_spacing_reserve
from planner.development_spread import panel_caps
from planner.development_layout_fit import fit_walk, prefix_fit
from planner.development_stations import far_point_bar
from planner.development_tiler import segments_of
from planner.development_travel import travel_hosts
from planner.development_walk import (
    WALK_ATTEMPTS_MAX,
    affordable_devices,
    draw_walk,
    has_ground,
)
from planner.pile_waves import sized_waves


@dataclass(frozen=True)
class DevelopmentDraw:
    """The accepted draw: the walk, what it laid out, and how many draws it took to reach it."""
    devices: tuple[str, ...]
    panel_bars: tuple[int, ...]                  # per walk position; 0 for a ground
    quotas: tuple[int, ...]                      # panels per key area
    blocks: tuple[tuple[int, int, str], ...]     # (start_bar, bars, device)
    cells: tuple[tuple[TradeCell, ...], ...]     # per block; a panel's one cell is its departure
    links: LinkDraw
    pile_size: int
    pile_waves: tuple[int, ...]                  # the pile's entries per wave; () for no pile
    travel_bars: tuple[int, ...]                 # the travelling strettos' hosts, bar order
    ruler: tuple[int, int, int]                  # (W1 run, Bach's bound, journey run)
    attempts: int = 0
    rejected: tuple[tuple[str, int], ...] = ()


def pile_opener(*, waves: tuple[int, ...], entry_bars: int) -> int:
    """The bars the far point's OPENING GROUND needs: the pile the ledger owes, in its WAVES
    (`planner.pile_waves`) -- each wave's entries, one per `entry_bars`, abutting, then the
    shortest renderable episode -- so a pile that breaks into bursts pays for the episode between
    them (operator ruling 2026-09-28). `spaced_pile_opener` adds the W1 spacing reserve.

    When the ledger owes no pile (`waves == (1,)`) this is exactly `minimum`, a statement and an
    episode, which every other key area opens with."""
    assert waves and all(entries >= 1 for entries in waves), (
        f"pile waves {waves}: every wave holds at least one entry, and no pile is the arrival "
        f"alone, (1,) -- `pile_waves.pile_waves` builds them")
    return sum(waves) * entry_bars + len(waves) * MIN_EPISODE_BARS


def spaced_pile_opener(*, waves: tuple[int, ...], entry_bars: int, slice_name: str) -> int:
    """Physical room for the pile plus any space needed to vary its final gap under W1."""
    return pile_opener(waves=waves, entry_bars=entry_bars) + pile_spacing_reserve(
        waves=waves, entry_bars=entry_bars, floor=MIN_EPISODE_BARS, slice_name=slice_name)


def draw_development(
    *, brief: ResolvedBrief, entry_bars: int, key_journey: list[tuple[int, str]], dev_start: int,
    recap_bar: int, ledger: ExhibitionLedger, waves: tuple[int, ...], cadence_bars: frozenset[int],
) -> DevelopmentDraw:
    """The first draw of the seed's streams that meets all six conditions, or a refusal. *waves*
    is the ledger's pile laid out in time (`pile_waves.pile_waves`), read wherever the pile is."""
    assert dev_start == 1 + brief.thematic_voices * entry_bars, (
        f"the development starts at bar {dev_start}, not after the {brief.thematic_voices}-voice "
        f"exposition of {entry_bars}-bar statements from bar 1 -- the ruler reads the exposition "
        f"as that chain (entry_planner_spans._append_exposition_entries)")
    span: range = range(dev_start, recap_bar)
    boundaries: frozenset[int] = frozenset(b for b, _k in key_journey if b in span)
    segments: list[range] = segments_of(
        first_bar=dev_start, last_bar=recap_bar - 1, boundaries=boundaries,
        cadence_bars=cadence_bars)
    minimum: int = entry_bars + MIN_EPISODE_BARS
    grammar: ScheduleGrammar = development_grammar(brief=brief)
    corpus: PanelCorpus = load_panel_corpus(slice_name=brief.device_grammar, grammar=grammar)
    link_rng: random.Random = random.Random(brief.seed + SEED_FORM_LINK_SALT)
    links: LinkDraw = draw_links(
        slice_name=brief.device_grammar, rng=link_rng, entry_bars=entry_bars,
        floor=MIN_EPISODE_BARS)
    streams: tuple[random.Random, ...] = (
        random.Random(brief.seed + SEED_FORM_WALK_SALT),
        random.Random(brief.seed + SEED_FORM_SPAN_SALT), link_rng)
    far_point: int | None = far_point_bar(key_journey=key_journey, span=span)
    max_devices: int = affordable_devices(
        tileable=sum(len(segment) for segment in segments), segments=len(boundaries) + 1,
        minimum=minimum)
    rejected: Counter = Counter()
    for attempt in range(1, WALK_ATTEMPTS_MAX + 1):
        got: DevelopmentDraw | str = _attempt(
            brief=brief, grammar=grammar, corpus=corpus, streams=streams, links=links,
            segments=segments, far_point=far_point, arrivals=(*sorted(boundaries), recap_bar),
            exposition=tuple(range(1, dev_start, entry_bars)), entry_bars=entry_bars,
            ledger=ledger, waves=waves, max_devices=max_devices)
        if isinstance(got, str):
            rejected[got] += 1
            continue
        return replace(got, attempts=attempt, rejected=tuple(sorted(rejected.items())))
    assert False, _refusal(
        brief=brief, segments=segments, ledger=ledger, waves=waves, entry_bars=entry_bars,
        corpus=corpus, rejected=rejected)


def _attempt(
    *, brief: ResolvedBrief, grammar: ScheduleGrammar, corpus: PanelCorpus,
    streams: tuple[random.Random, ...], links: LinkDraw, segments: list[range],
    far_point: int | None, arrivals: tuple[int, ...], exposition: tuple[int, ...],
    entry_bars: int, ledger: ExhibitionLedger, waves: tuple[int, ...], max_devices: int,
) -> DevelopmentDraw | str:
    """One draw: the accepted development, or the name of the condition it failed."""
    walk_rng, span_rng, link_rng = streams
    minimum: int = entry_bars + MIN_EPISODE_BARS
    opener: int = spaced_pile_opener(
        waves=waves, entry_bars=entry_bars, slice_name=brief.device_grammar)
    fits = prefix_fit(segments=segments, corpus=corpus, entry_bars=entry_bars,
                      floor=MIN_EPISODE_BARS, far_point=far_point, opener=opener)
    if exchanges := len(ledger.exchanges()):
        devices, panel_bars = exchange_walk(
            grammar=grammar, rng=walk_rng, exchanges=exchanges,
            lengths=exchange_panel_lengths(corpus=corpus, entry_bars=entry_bars, floor=MIN_EPISODE_BARS))
    else:
        devices = draw_walk(
            grammar=grammar, rng=walk_rng, bars_of=bars_of_grammar(grammar=grammar),
            span_bars=sum(len(segment) for segment in segments), max_devices=max_devices, fits_prefix=fits)
        if not has_ground(devices=devices):
            return "no ground block"
        panel_bars = draw_panel_bars(
            devices=devices, corpus=corpus, rng=span_rng, entry_bars=entry_bars, floor=MIN_EPISODE_BARS)
    caps = panel_caps(segments=segments, devices=devices, far_point=far_point,
                      minimum=minimum, pile_opener=opener, corpus=corpus)
    panels = sum(1 for d in devices if d not in GROUND_DEVICES)
    if panels > sum(caps):
        return "the key areas cannot seat this walk"
    fit = fit_walk(segments=segments, caps=caps, panels=panels, devices=devices, panel_bars=panel_bars,
                   minimum=minimum, far_point=far_point, pile_opener=opener)
    if fit is None:
        return "a key area cannot hold its slice"
    quotas, layouts = fit
    pile_size: int = pile_size_for(brief=brief, layouts=layouts, far_point=far_point,
                                   ledger=ledger, waves=waves, entry_bars=entry_bars,
                                   minimum=minimum)
    piled: tuple[int, ...] = sized_waves(waves=waves, pile_size=pile_size)
    blocks, cells = realise(layouts=layouts, entry_bars=entry_bars, links=links, rng=link_rng,
                            far_point=far_point, pile=piled, floor=MIN_EPISODE_BARS,
                            minimum=minimum)
    ruler: tuple[int, int, int] = _ruler(
        cells=cells, segments=segments, arrivals=arrivals, entry_bars=entry_bars,
        exposition=exposition, slice_name=brief.device_grammar)
    if ruler[0] > ruler[1]:
        return "a W1 run above the bound"
    travel: tuple[int, ...] = travel_hosts(
        blocks=blocks, cells=cells, arrivals=arrivals[:-1], far_point=far_point,
        pile_size=pile_size, wanted=len(ledger.travelling()))
    if len(travel) < len(ledger.travelling()):
        return "too few hosts for the travelling strettos"
    return DevelopmentDraw(
        devices=devices, panel_bars=panel_bars, quotas=tuple(quotas), blocks=blocks, cells=cells,
        links=links, pile_size=pile_size, pile_waves=piled, travel_bars=travel, ruler=ruler)


def _ruler(
    *, cells: tuple[tuple[TradeCell, ...], ...], segments: list[range], arrivals: tuple[int, ...],
    entry_bars: int, exposition: tuple[int, ...], slice_name: str,
) -> tuple[int, int, int]:
    """(W1 run, Bach's bound, journey run) over the plan's WHOLE entry list: the exposition, every
    cell's statement, and the peroration (the last of *arrivals*)."""
    bars: list[int] = [
        *exposition, *(cell.entry_bar for block in cells for cell in block), arrivals[-1]]
    forced: frozenset[int] = forced_gaps(
        bars=bars, area_starts=[s.start for s in segments],
        area_lengths=[len(s) for s in segments], arrivals=arrivals,
        minimum=entry_bars + MIN_EPISODE_BARS)
    w1, journey = equal_gap_run(
        gaps_sl=[Fraction(b - a, entry_bars) for a, b in zip(bars, bars[1:])], forced=forced)
    return w1, bach_bound(slice_name=slice_name), journey


def _refusal(
    *, brief: ResolvedBrief, segments: list[range], ledger: ExhibitionLedger,
    waves: tuple[int, ...], entry_bars: int, corpus: PanelCorpus, rejected: Counter,
) -> str:
    """The refusal: the five conditions, the areas, what an exchange panel needs, the tally."""
    shortest: int = min((n for d in sorted(EXCHANGE_DEVICES & set(corpus.span_runs))
                         for n in corpus.span_runs[d] if n >= MIN_EPISODE_BARS), default=0)
    minimum: int = entry_bars + MIN_EPISODE_BARS
    pile_floor: int = ledger.pile_floor()
    pile: str = (
        f"the far point's opening ground needs "
        f"{spaced_pile_opener(waves=waves, entry_bars=entry_bars, slice_name=brief.device_grammar)} "
        f"bars (the {pile_floor}-entry pile the ledger owes, in waves {list(waves)}, and an "
        f"episode after each wave with room for W1 spacing)" if pile_floor > 1 else
        "the ledger owes no pile at the far point")
    return (
        f"{WALK_ATTEMPTS_MAX} draws of the {brief.device_grammar} walk over the development's key "
        f"areas of {[len(s) for s in segments]} bars met none of the six conditions: the walk "
        f"carries a ground block; it carries the {len(ledger.exchanges())} exchange-capable "
        f"panel(s) the exhibition owes; the key areas seat its panels (at most {corpus.area_max} "
        f"per key area, and the home area at most {corpus.home_max}, a sequence into the first "
        f"arrival); every key area holds its slice -- an exchange panel needs "
        f"{entry_bars + shortest + minimum} bars in one key area ({entry_bars} of subject, the "
        f"shortest mined exchange span of {shortest} and the area's {minimum}-bar opening "
        f"ground), and {pile}; no W1 run of equal entry gaps exceeds Bach's bound of "
        f"{bach_bound(slice_name=brief.device_grammar)}; and {len(ledger.travelling())} "
        f"travelling stretto(s) find hosts off the far point's key. Draws rejected: "
        f"{dict(rejected)}. "
        f"Lengthen the body (the genre's length draw: GENRE_BARS_RANGE, or its mined length "
        f"distribution), shorten the key path or narrow the genre's deploy_exchange -- never a "
        f"shortened block or a relaxed bound (L021)")
