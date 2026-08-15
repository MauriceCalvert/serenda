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
from common.constants_planner_axes import SEED_AXIS_PEER_SALT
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


def stamp_peer_grammar(
    *, spans: list[FigurationSpec], seed: int, metre: tuple[int, int], total_bars: int,
    path: Path = PEER_RHYTHM_TABLE_PATH,
) -> list[FigurationSpec]:
    """Draw the piece's peer rhythm on its own salt and stamp it onto every spun_dialogue span
    (A005: drawn once in the planner, read by the executor).

    Two draws off one stream. First the piece's DENSITY from the mined population (its
    overall busyness); the tilt `density / population-median` scales the per-slot rates so a
    denser draw attacks more and a sparser one less (the population's own median is the
    neutral point, so nothing here is an authored number). Then, PER BAR, an independent
    weighted coin per 16th slot -- attack it with probability `rate * tilt` -- so every bar's
    rhythm differs (the corpus's bar-to-bar variance) and the peer runs at the corpus's
    ABSOLUTE rate rather than a fixed fraction of the figure, which is what makes it CONTRAST
    a dense running figure instead of doubling it (operator ear 2026-08-14: the fraction-of-
    figure peer read as "one rhythm repeated ad nauseam").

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
    rates = table.profile(metre=f"{metre[0]}/{metre[1]}").rates
    patterns: tuple[tuple[int, ...], ...] = tuple(
        tuple(i for i, rate in enumerate(rates) if rng.random() < min(1.0, rate * tilt))
        for _ in range(max(0, total_bars))
    )
    grammar = PeerBarGrammar(patterns=patterns, rates=rates)
    return [
        replace(sp, peer_grammar=grammar) if sp.figure_family == _DIALOGUE_FAMILY else sp
        for sp in spans
    ]
