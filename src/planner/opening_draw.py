"""The free opening's per-piece draw (docs/Tier3_Design/toccata.md S6d.2 item 1): which Bach opening's measurements a
sectional piece's sweep and the struck support after it take, decided once from the seed (A005).

Three draws, each on its own salt and each taking its row WHOLE, from the rows of the piece's own metre only (F1):

1. **The landing**: one hand-over row landing in the BASS. A landing into a chord's TOP is measured (910: C#4 -> B#3)
   and not drawn at T1: its chord is struck by both hands (G#2 D#3 G#3 B#3, 16 semitones, wider than a hand's
   reach of 10), and T1 strikes one-hand chords only (S6c.5); the one-hand dyad that stood in for it landed low and
   read as a wrong turning (Bob, capriccio Cm/1000, 2026-10-07).
2. **The Adagio opening**: one Adagio-opening row, for its RATES only (strikes, chord sizes, runner values, its
   smallest runner gap). The runner's LARGEST gap above the support is the population's, over every row whatever its
   metre (18 semitones, 58/58 attacks): it is a vertical fact, not a per-bar rate, and a single row's (910: 10) left a
   one-hand support's runner no room.
3. **The free line**: one free-line row whose LAST note sits low in its compass (`end_height` below the middle), so
   the contour it was measured with can land in the bass without being moved off the keyboard (the critique's M7).
   It runs at the FASTEST note value its pool witnesses (911's 32nd), keeping its note count over proportionally
   fewer bars (`_at_fastest`; his ruling 2026-10-07, "speed up": a piece has one tempo, slow enough for the Adagio, so
   913's broken chords in 16ths played at half the 911 scale's note rate and were not "fast enough"; Bach notates
   913 in 16ths under a free, fast tempo the corpus does not record, toccata.md S6d.7).

The pools are stated n/n by `tools/research/mine_toccata_openings.py`'s rows; an empty pool is refused naming the metre and
the file, never filled from another metre.
"""
from __future__ import annotations

import random
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from common.domain_support import SupportDraw
from common.domain_sweep import LANDING_BASS, SweepDraw
from planner.opening_witnesses import (
    AdagioRow, FreeLineRow, HandoverRow, OpeningWitnesses, load_opening_witnesses, opening_witnesses_path,
)

_LANDING_SALT: int = 0x0FE2      # the landing's stream (separate from every other plan draw)
_ADAGIO_SALT: int = 0xADA9       # the Adagio opening's stream
_LINE_SALT: int = 0x5EE9         # the free line's stream
_COMPASS_MIDDLE: float = 0.5     # the share of the compass dividing a low landing from a high one
_DOMINANT_FUNCTION: str = "dominant"
_DOMINANT_DEGREES: frozenset[int] = frozenset({5, 7})


@lru_cache(maxsize=None)
def _witnesses(path: Path) -> OpeningWitnesses:
    return load_opening_witnesses(path)


def witnesses_for(*, named: str, genre: str) -> OpeningWitnesses:
    """The genre's witness artefact, loaded once per process."""
    return _witnesses(opening_witnesses_path(named=named, source=f"genre {genre!r}: plan_models"))


def _pool(rows, *, metre: tuple[int, int], what: str, named: str) -> list:
    pool = sorted((r for r in rows if r.metre == metre), key=lambda r: r.work)
    assert pool, (f"{named}: no {what} row in {metre[0]}/{metre[1]}; the free opening draws only rows of the piece's "
                  f"own metre -- compose in a metre the witnesses were measured in")
    return pool


def _at_fastest(*, line: FreeLineRow, pool: list[FreeLineRow]) -> tuple[Fraction, int]:
    """*line*'s note value and bars at the pool's fastest note value, its note count kept (module docstring item 3)."""
    fastest: Fraction = min(r.currency for r in pool)
    bars: Fraction = line.bars * fastest / line.currency  # lawcheck: L028 bars scaled by a ratio of two note values
    assert bars.denominator == 1 and bars >= 1, (
        f"free line {line.work}: {line.bars} bars of {line.currency} do not fill whole bars at {fastest} -- the "
        f"witness rows must keep the note count a whole number of bars at the pool's fastest value")
    return fastest, int(bars)


def draw_opening(*, named: str, genre: str, metre: tuple[int, int], seed: int) -> tuple[SweepDraw, SupportDraw]:
    """The piece's sweep draw and support draw (module docstring)."""
    w: OpeningWitnesses = witnesses_for(named=named, genre=genre)
    hand: HandoverRow = random.Random(seed + _LANDING_SALT).choice(_pool(
        (h for h in w.handover if h.into == LANDING_BASS), metre=metre, what="bass hand-over", named=named))
    adagio: AdagioRow = random.Random(seed + _ADAGIO_SALT).choice(_pool(
        w.adagio_opening, metre=metre, what="Adagio-opening", named=named))
    lines: list[FreeLineRow] = _pool((r for r in w.free_line if r.end_height < _COMPASS_MIDDLE), metre=metre,
                                     what="low-ending free-line", named=named)
    line: FreeLineRow = random.Random(seed + _LINE_SALT).choice(lines)
    currency, bars = _at_fastest(line=line, pool=lines)
    sweep = SweepDraw(
        witness=line.work, family=line.family, currency=currency, bars=bars, compass=line.compass,
        apex_at=line.apex_at, nadir_at=line.nadir_at, start_height=line.start_height, end_height=line.end_height,
        scale_runs=line.scale_runs, harmony_spans=line.harmony_spans, landing_witness=hand.work,
        landing=hand.into, landing_step=hand.step, next_root_degree=hand.start_root_degree,
        next_applied=hand.start_function == _DOMINANT_FUNCTION and hand.start_root_degree not in _DOMINANT_DEGREES)
    support = SupportDraw(
        witness=adagio.work, bars=adagio.bars, struck_per_bar=adagio.struck_per_bar,
        struck_sizes=adagio.struck_sizes, runner_onsets_per_bar=adagio.runner_onsets_per_bar,
        runner_gap_min=adagio.runner_gap_min, runner_gap_max=max(r.runner_gap_max for r in w.adagio_opening),
        runner_gap_median=adagio.runner_gap_median,
        inner_value=adagio.inner_value, runner_apex_at=adagio.runner_apex_at,
        runner_start_height=adagio.runner_start_height)
    return sweep, support
