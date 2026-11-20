"""A spun piece's PHRASE ENDS, the only places it may breathe (the BR design's S3.1; his "phrase ends sound like good
points", R-4, and "Yes, count them", R-7): plan facts only, read before fill 1.

A phrase end is the LAST bar of a planned unit; the breath sounds at its end, before the next unit's downbeat.

- **The device schedule** (prelude, praeludium): every interior phrase close (`Phrase.close_name` neither the
  terminal phrase nor one the final prep closes); every device-block seam where the key changes (`block_key`) or,
  failing that, the runner part changes (`block_turn`); every owner-turn hand-over between two spun bars (`turn`).
- **The phase-bank arch** (BR.0's, restored by his answer 6, 2026-10-07 (survey_2026-10-07_constraints S5): "the arch
breathes" -- all 44 plans over the 65 s ceiling
  were arches): the circle's SEAM, every SPIN bar whose station is the circle's last (`STATIONS_SPIN[-1]`, ii, before
  IV restarts it), read from the spans' own `progression`, never a bar modulus (L028b); the SPIN's last bar
  (`spin_end`); the HEAD's last bar (`head`). A hand-trade counts only where it coincides with one of these (its `turn`
  kind is then recorded beside). (BR.1b had the arch breathe nowhere: its seam breath stopped on ii mid vi -> ii -> V,
  Bob 2026-10-01; a breath stamps no harmony, R-2, so the seam is the plan's own and Bob grades it under the
  2026-10-07 scale.)

Never a phrase end: a bar outside a spun span (the pedal spans), a runner-alone span, the body's last bar.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction

from common.constants import SPUN_FIGURE_FAMILIES
from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.constants_breath import (
    BREATH_KIND_BLOCK_KEY,
    BREATH_KIND_BLOCK_TURN,
    BREATH_KIND_HEAD,
    BREATH_KIND_PHRASE,
    BREATH_KIND_SEAM,
    BREATH_KIND_SPIN_END,
    BREATH_KIND_TURN,
)
from common.constants_phase_bank_arch import STATIONS_SPIN
from common.constants_phrase_grammar import PHRASE_CLOSE_BY_FINAL_PREP, PHRASE_CLOSE_TERMINAL
from common.domain import FigurationSpec, HarmonicGrid
from planner.phrase_plan import Phrase
from register.chord_window import bar_windows
from register.span_frame import texture_of

# The closes that are no interior arrival: the body's last phrase and a phrase the final prep closes.
_NO_BREATH_CLOSES: frozenset[str] = frozenset({PHRASE_CLOSE_TERMINAL, PHRASE_CLOSE_BY_FINAL_PREP})


def interior_phrase_bars(phrases: Sequence[Phrase]) -> frozenset[int]:
    """The closing bars of phrases that finish under their own harmony."""
    return frozenset(p.start_bar + p.bars - 1 for p in phrases if p.close_name not in _NO_BREATH_CLOSES)


def device_phrase_ends(*, figurations: Sequence[FigurationSpec], harmonic_grid: HarmonicGrid,
                       phrases: Sequence[Phrase], blocks: Sequence[tuple[int, int, str]],
                       bar_length: Fraction) -> dict[int, frozenset[str]]:
    """bar -> kinds for a device-schedule piece: its interior phrase closes, its device-block seams at a key or
    runner change, its owner-turn hand-overs."""
    runners = _runners(figurations)
    ends: dict[int, set[str]] = {}
    _add(ends, interior_phrase_bars(phrases), BREATH_KIND_PHRASE)
    seams = {start - 1: _seam_kind(bar=start - 1, runners=runners, harmonic_grid=harmonic_grid,
                                   bar_length=bar_length) for start, _bars, _device in blocks[1:]}
    for kind in (BREATH_KIND_BLOCK_KEY, BREATH_KIND_BLOCK_TURN):
        _add(ends, (bar for bar, seam in seams.items() if seam == kind), kind)
    _add(ends, _turns(runners), BREATH_KIND_TURN)
    return _breathing(ends=ends, figurations=figurations)


def arch_phrase_ends(*, figurations: Sequence[FigurationSpec], head: FigurationSpec,
                     spin: Sequence[FigurationSpec]) -> dict[int, frozenset[str]]:
    """bar -> kinds for the phase-bank arch: the HEAD's end, the circle's seams, the SPIN's end; a hand-trade
    recorded only where it coincides with one of them."""
    ends: dict[int, set[str]] = {}
    _add(ends, (head.start_bar + head.bars - 1,), BREATH_KIND_HEAD)
    _add(ends, (fg.start_bar + i for fg in spin for i, degree in enumerate(fg.progression)
                if degree == STATIONS_SPIN[-1]), BREATH_KIND_SEAM)
    _add(ends, (spin[-1].start_bar + spin[-1].bars - 1,), BREATH_KIND_SPIN_END)
    _add(ends, set(ends) & _turns(_runners(figurations)), BREATH_KIND_TURN)
    return _breathing(ends=ends, figurations=figurations)


def _add(ends: dict[int, set[str]], bars: Iterable[int], kind: str) -> None:
    for bar in bars:
        ends.setdefault(bar, set()).add(kind)


def _seam_kind(*, bar: int, runners: Mapping[int, int], harmonic_grid: HarmonicGrid,
               bar_length: Fraction) -> str | None:
    """The kind of the device-block seam after *bar*: a key change, else a runner change, else none."""
    out_key = bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid)[-1].slot.local_key
    if out_key != bar_windows(bar=bar + 1, bar_length=bar_length, grid=harmonic_grid)[0].slot.local_key:
        return BREATH_KIND_BLOCK_KEY
    if bar in runners and bar + 1 in runners and runners[bar] != runners[bar + 1]:
        return BREATH_KIND_BLOCK_TURN
    return None


def _runners(figurations: Sequence[FigurationSpec]) -> dict[int, int]:
    """The runner part of every bar of a spun span, a runner-alone span's included (its turn is a hand-over too)."""
    return {bar: texture_of(spec=f).runner for f in figurations if f.figure_family in SPUN_FIGURE_FAMILIES
            for bar in range(f.start_bar, f.start_bar + f.bars)}


def _turns(runners: Mapping[int, int]) -> frozenset[int]:
    """The bars after which the runner part changes between two spun bars: the owner-turn hand-overs."""
    return frozenset(bar for bar in runners if bar + 1 in runners and runners[bar] != runners[bar + 1])


def _breathing(*, ends: Mapping[int, set[str]], figurations: Sequence[FigurationSpec]) -> dict[int, frozenset[str]]:
    """*ends* less every bar that is no phrase end: outside a spun span, in a runner-alone span, the body's last, and
    one strictly inside a co-run turn (A3b, output/nvoice_parts/a3b/design.md S4.1: a breath never falls inside two
    parts running at once; its last bar stays a candidate, judged by the suit)."""
    spans = {bar: f for f in figurations for bar in range(f.start_bar, f.start_bar + f.bars)}
    return {bar: frozenset(kinds) for bar, kinds in sorted(ends.items())
            if bar in spans and bar < max(spans) and spans[bar].figure_family in SPUN_FIGURE_FAMILIES
            and not texture_of(spec=spans[bar]).runner_alone
            and not (spans[bar].figure_family == FIGURE_FAMILY_CORUN and bar + 1 in spans
                     and spans[bar + 1].figure_family == FIGURE_FAMILY_CORUN)}
