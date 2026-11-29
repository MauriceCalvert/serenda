"""Where the chord-quality artefact lives, and the per-piece context built from it.

One accessor, so the path is written once and the table is parsed once per process
(`close_shape.py` is the pattern). The table is immutable and its validation is
expensive relative to a compose, but the PROFILE is per piece and per seed, so the cache
holds the table only and the profile is drawn on every call.

**The path is the STAGED artefact, deliberately.** `tools/research/mine_chord_quality.py` writes
`data/mined/_corpus/`, and promotion into `data/grammars/` is a separate, considered act
(S10.3) that has not happened: the table has not been auditioned. Promotion is this one
constant plus moving the file -- and until then the engine reads what was actually mined,
rather than a promoted copy nobody compared against it.
"""
from __future__ import annotations
from common.constants import MINED_DIR

import random
from pathlib import Path

from axis_draw.axis_streams import axis_rng
from common.constants_planner_axes import SEED_AXIS_QUALITY_SALT
from planner.harmonic_planner_resolve import QualityContext
from planner.quality_draw import draw_piece_profile
from planner.quality_table import QualityTable, load_quality_table

QUALITY_TABLE_PATH: Path = (
    MINED_DIR / "_corpus" / "chord_quality.yaml"
)
_CACHE: dict[str, QualityTable] = {}


def quality_table(*, path: Path = QUALITY_TABLE_PATH) -> QualityTable:
    """The mined table, parsed and validated once per process."""
    key: str = str(path)
    if key not in _CACHE:
        _CACHE[key] = load_quality_table(path=path)
    return _CACHE[key]


def quality_context(*, seed: int, path: Path = QUALITY_TABLE_PATH,
                    raised_sixth_rises: bool = False) -> QualityContext:
    """The piece's quality context: the shared table, ITS OWN profile, its own stream.

    The profile is drawn here rather than by the caller so there is exactly one site at
    which a piece acquires its harmonic colour (S18 Q1a, "drawn once and stamped"). Two
    seeds get two profiles; one seed gets the same profile every time it is composed.
    *raised_sixth_rises* opts a model into `planner.raised_sixth` (toccata.md S6l.11).
    """
    table: QualityTable = quality_table(path=path)
    return QualityContext(
        table=table,
        profile=draw_piece_profile(seed=seed, table=table),
        rng=_chord_stream(seed=seed),
        raised_sixth_rises=raised_sixth_rises,
    )


def _chord_stream(*, seed: int) -> random.Random:
    """The per-chord draw stream, distinct from the profile's (S6.3)."""
    return axis_rng(seed=seed, salt=SEED_AXIS_QUALITY_SALT)
