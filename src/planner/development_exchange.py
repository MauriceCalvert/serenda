"""Reserve exchange panels from the selected subject's exhibition ledger."""

import random
from functools import cache

from common.domain import GROUND_DEVICE
from common.domain_development import CLOSE_DEVICE
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from planner.development_panels import PanelCorpus, SEQUENCE_DEVICES


def exchange_panel_lengths(*, corpus: PanelCorpus, entry_bars: int, floor: int) -> dict[str, int]:
    """Shortest playable mined span of each exchange sequence, including its entry."""
    return {
        device: entry_bars + min(eligible)
        for device in sorted(SEQUENCE_DEVICES & corpus.span_runs.keys())
        if (eligible := [bars for bars in corpus.span_runs[device] if bars >= floor])
    }


def exchange_area_counts(*, corpus: PanelCorpus, areas: int, exchanges: int) -> dict[int, int]:
    """Spread obligations over the key areas within the slice's panel capacities."""
    limits = [corpus.home_max, *([corpus.area_max] * (areas - 1))]
    reserved: dict[int, int] = {}
    for _ in range(exchanges):
        available = [area for area, limit in enumerate(limits) if reserved.get(area, 0) < limit]
        assert available, f"{exchanges} exchanges exceed the panel capacity of {areas} key areas."
        area = min(available, key=lambda index: (reserved.get(index, 0), index == 0, -index))
        reserved[area] = reserved.get(area, 0) + 1
    return reserved


def exchange_walk(
    *, grammar: ScheduleGrammar, rng: random.Random, lengths: dict[str, int], exchanges: int,
) -> tuple[str, ...]:
    """Draw a complete grammar path containing the owed exchange sequences.

    *lengths* names the playable exchange devices (`exchange_panel_lengths`); only its keys are
    read. The path carries no spans: the caller draws each panel's span from the mined histogram
    on the piece's span stream (`development_panels.draw_panel_bars`), as for any other walk.
    Fixing every exchange panel at its shortest span left the redraw loop nothing to vary, so an
    area split into equal gaps once was split so on every attempt and the ruler refused them all."""
    assert grammar.start.get(GROUND_DEVICE), "The exchange walk needs a ground opener."

    @cache
    def ways(previous: str, remaining: int) -> int:
        row = grammar.transitions[previous]
        if remaining == 0:
            return row.get(CLOSE_DEVICE, 0)
        return sum(row.get(device, 0) * ways(device, remaining - 1)
                   for device in lengths if device in row)

    path = [GROUND_DEVICE]
    for remaining in range(exchanges, 0, -1):
        row = grammar.transitions[path[-1]]
        choices = [device for device in lengths if device in row and ways(device, remaining - 1)]
        assert choices, f"{grammar.type_name} cannot express {exchanges} exchange panels."
        weights = [row[device] * ways(device, remaining - 1) for device in choices]
        path.append(rng.choices(choices, weights=weights)[0])
    return tuple(path)
