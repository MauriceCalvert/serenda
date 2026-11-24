"""Exchange obligations reserve real sequence panels before development is tiled."""

import random

from common.domain import GROUND_DEVICE
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from planner.development_exchange import exchange_area_counts, exchange_panel_lengths, exchange_walk
from planner.development_panels import PanelCorpus


def check_exchange_walk_carries_three_owed_panels() -> None:
    up = "D.sequence.up"
    down = "D.sequence.down"
    close = "D.close"
    grammar = ScheduleGrammar(
        type_name="exhibition", r_default=0.9, start={GROUND_DEVICE: 1},
        transitions={GROUND_DEVICE: {up: 1}, up: {down: 1, close: 8},
                     down: {up: 1, close: 8}},
        members=(), span_bars={},
    )
    corpus = PanelCorpus(span_runs={up: {3: 2}, down: {4: 3}}, area_max=2, home_max=1)
    lengths = exchange_panel_lengths(corpus=corpus, entry_bars=1, floor=2)
    walk, spans = exchange_walk(grammar=grammar, rng=random.Random(7), lengths=lengths, exchanges=3)
    assert walk == (GROUND_DEVICE, up, down, up)
    assert spans == (0, 4, 5, 4)
    assert exchange_area_counts(corpus=corpus, areas=4, exchanges=3) == {1: 1, 2: 1, 3: 1}
