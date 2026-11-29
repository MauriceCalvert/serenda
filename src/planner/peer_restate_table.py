"""The mined peer-RESTATEMENT population, loaded and checked (his Q2 ruling, 2026-10-02; peer_rhythm_grammar.md S7).

`data/mined/_corpus/peer_restate.yaml` -- written by `tools/research/mine_peer_rhythm.py` beside the peer-rhythm artefact,
over the same two-actuator clavier population: per movement, the share of its consecutive two-voice bars in which
the peer keeps the previous bar's rhythm. A piece draws ITS rate from the population on its own salt
(`planner.peer_rhythm_source`), never a pooled constant -- the 2026-08-14 rule. External data, so every field is
checked once here: a rate outside [0, 1], a pair count under the mine's floor, a population too small to draw from
(`HULL_MIN_POPULATION`), a missing corpus stamp. A missing artefact is a THROW: there is no authored rate to fall
back to.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from axis_draw.axis_artefact import parse_corpus_stamp
from common.constants import HULL_MIN_POPULATION
from common.constants_two_voice_texture import MIN_TWO_VOICE_BARS


def load_peer_restate(*, path: Path) -> tuple[float, ...]:
    """The drawable restatement rates, ascending (the `rng.choice` target)."""
    assert path.is_file(), (
        f"peer-restatement artefact not found: {path}. Mine it with `python tools/research/mine_peer_rhythm.py` -- an "
        f"authored rate is exactly what the 2026-08-14 ruling forbids")
    source: str = str(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and isinstance(raw.get("meta"), dict), (
        f"{source}: the artefact must be a mapping with a `meta` mapping carrying the corpus stamp")
    parse_corpus_stamp(raw=raw["meta"].get("corpus"), source=source)
    rows = raw.get("restate_population")
    assert isinstance(rows, list) and len(rows) >= HULL_MIN_POPULATION, (
        f"{source}: `restate_population` must list at least HULL_MIN_POPULATION ({HULL_MIN_POPULATION}) "
        f"movements to draw a piece's rate from, got {len(rows) if isinstance(rows, list) else rows!r} -- re-mine")
    rates: list[float] = []
    for i, row in enumerate(rows):
        assert isinstance(row, dict) and set(row) == {"catalog_number", "ordinal", "pairs", "restate"}, (
            f"{source}: restate_population[{i}] must carry exactly catalog_number, ordinal, pairs, restate: {row!r}")
        assert isinstance(row["pairs"], int) and not isinstance(row["pairs"], bool) and (
                row["pairs"] >= MIN_TWO_VOICE_BARS), (
            f"{source}: restate_population[{i}] pairs must be an int at or above the mine's floor "
            f"{MIN_TWO_VOICE_BARS}, got {row['pairs']!r}")
        rate = row["restate"]
        assert isinstance(rate, (int, float)) and not isinstance(rate, bool) and 0.0 <= rate <= 1.0, (
            f"{source}: restate_population[{i}] restate must be a share in [0, 1], got {rate!r}")
        rates.append(float(rate))
    return tuple(sorted(rates))
