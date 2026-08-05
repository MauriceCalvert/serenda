"""Falsifiable checks for the device-schedule cell DRAW (composition_model.device_schedule_cells).

The draw is where the 2026-07-13 cell law was rescoped (operator, 2026-08-04): a PRELUDE
cell is a FIGURE from the slice's mined vocabulary, an IMITATIVE cell is still a SUBJECT
from the generator, and which one a piece gets is its genre's declared `cell_source`. So
the properties here are: the dispatch is by genre and never by a default; the gates the
ruling kept (metre, no_repeat, seatability) actually reject; and a draw that finds nothing
throws naming every gate's toll rather than shipping an unusable cell.

The vocabulary is written per test as a tmp YAML, so these never depend on which slice is
currently promoted -- a mined file is data that changes at each mining run.
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

import pytest

from common.domain import GestureCell
from composition_model import device_schedule_cells as cells_mod
from composition_model.device_schedule_cells import (
    CELL_SOURCE_GENERATOR,
    CELL_SOURCE_MINED,
    draw_cell,
)

_S = Fraction(1, 16)
_E = Fraction(1, 8)
_Q = Fraction(1, 4)

# Four quaver-cells spanning a half bar, and one that spans 3/8 (which 4/4 cannot tile).
_FOUR_QUAVERS = ([2, 2, 2], [_E, _E, _E, _E])
_THREE_QUAVERS = ([2, 2], [_E, _E, _E])
_DRONE = ([0, 0, 0], [_E, _E, _E, _E])


def _vocab_yaml(entries: list[tuple[list[int], list[Fraction]]]) -> str:
    lines = ["meta:", "  slice: fixture", "cells:"]
    for i, (ivs, durs) in enumerate(entries):
        lines += [f"  - source: {{catalog_number: '{800 + i}', ordinal: 1}}",
                  f"    intervals: [{', '.join(str(v) for v in ivs)}]",
                  f"    durations: [{', '.join(str(d) for d in durs)}]"]
    return "\n".join(lines) + "\n"


class _Brief:
    """The four fields the draw reads. A stand-in rather than a full ResolvedBrief: the
    draw's contract is exactly these, and a 40-field construction would hide that."""

    def __init__(self, *, cell_source: str = CELL_SOURCE_MINED, metre: tuple[int, int] = (4, 4),
                 schedule_type: str = "fixture", seed: int = 1000,
                 genre: str = "prelude_figural") -> None:
        self.cell_source = cell_source
        self.metre = metre
        self.schedule_type = schedule_type
        self.seed = seed
        self.genre = genre


def _install(tmp_path: Path, monkeypatch, entries, *, name: str = "fixture") -> None:
    """Point the draw at a tmp vocabulary, and clear the module's parse cache so one
    test's vocabulary cannot leak into the next."""
    (tmp_path / f"{name}_cells.yaml").write_text(_vocab_yaml(entries), encoding="utf-8")
    monkeypatch.setattr(cells_mod, "GRAMMARS_DIR", tmp_path)
    cells_mod._VOCAB_CACHE.clear()


# --- the dispatch -----------------------------------------------------------------------

def check_the_genre_declares_the_source(tmp_path: Path, monkeypatch) -> None:
    """A `mined` genre draws from the vocabulary -- the whole point of the rescope.
    REJECT: a draw that still called the generator would return a [1/16]*n running cell,
    which is not in this vocabulary at all."""
    _install(tmp_path, monkeypatch, [_FOUR_QUAVERS])
    cell = draw_cell(brief=_Brief(), rng=random.Random(1))
    assert cell == GestureCell(intervals=(2, 2, 2), durations=(_E, _E, _E, _E)), cell


def check_an_imitative_genre_still_goes_to_the_generator(monkeypatch) -> None:
    """The ruling rescoped the law; it did not revoke it. An imitative genre's cell is a
    SUBJECT and must still come from the kopfmotiv search. REJECT: repointing both paths
    would implement the ruling's generalisation rather than the ruling -- and would send
    `invention_schedule` to a vocabulary mined for a different question."""
    seen: dict = {}

    def _fake(*, brief, rng, seats):
        seen["called"] = True
        return GestureCell(intervals=(1,), durations=(_Q, _Q))

    monkeypatch.setattr(cells_mod, "generate_subject_cell", _fake)
    got = draw_cell(brief=_Brief(cell_source=CELL_SOURCE_GENERATOR), rng=random.Random(1))
    assert seen.get("called"), "an imitative genre must reach the subject generator"
    assert got.intervals == (1,)


def check_an_unknown_cell_source_is_rejected_naming_both(tmp_path: Path, monkeypatch) -> None:
    """REJECT: a genre-YAML typo. Falling through to a default is how a path silently kept
    a stale source through a rescope, so the message must name BOTH legal values."""
    _install(tmp_path, monkeypatch, [_FOUR_QUAVERS])
    with pytest.raises(AssertionError) as e:
        draw_cell(brief=_Brief(cell_source="minde"), rng=random.Random(1))
    assert CELL_SOURCE_MINED in str(e.value) and CELL_SOURCE_GENERATOR in str(e.value), e.value


# --- the gates the ruling kept ------------------------------------------------------------

def check_a_statement_that_does_not_divide_the_bar_is_skipped(tmp_path: Path,
                                                              monkeypatch) -> None:
    """A 3/8 statement in 4/4 would be truncated mid-figure every bar, destroying the very
    identity the vocabulary carries. REJECT: with only that cell available the draw must
    THROW, not tile it -- so here the divisible one must be chosen over it every time."""
    _install(tmp_path, monkeypatch, [_THREE_QUAVERS, _FOUR_QUAVERS])
    for seed in range(8):
        cell = draw_cell(brief=_Brief(), rng=random.Random(seed))
        assert cell.durations == (_E, _E, _E, _E), (
            f"seed {seed} drew a cell spanning 3/8, which 4/4 cannot tile: {cell}")


def check_a_repeated_pitch_cell_is_skipped(tmp_path: Path, monkeypatch) -> None:
    """The negative-musical gate the ruling kept from kopfmotiv: no consecutive repeated
    pitch. REJECT: a drone cell tiled per chord is the stutter the interest filters were
    built to reject, and provenance does not make it interesting."""
    _install(tmp_path, monkeypatch, [_DRONE, _FOUR_QUAVERS])
    for seed in range(8):
        cell = draw_cell(brief=_Brief(), rng=random.Random(seed))
        assert all(step != 0 for step in cell.intervals), f"seed {seed} drew a drone: {cell}"


def check_the_seat_gate_skips_and_the_draw_continues(tmp_path: Path, monkeypatch) -> None:
    """Feasibility is fixed at the DRAW (#0163): a cell whose reach over-runs the figure
    compass is skipped in favour of the next candidate, never clamped. REJECT: a draw that
    ignored `seats` would return the wide cell here."""
    wide = ([6, 6, 6], [_E, _E, _E, _E])
    _install(tmp_path, monkeypatch, [wide, _FOUR_QUAVERS])
    cell = draw_cell(brief=_Brief(), rng=random.Random(3),
                     seats=lambda c: max(abs(i) for i in c.intervals) <= 3)
    assert cell.intervals == (2, 2, 2), f"the unseatable cell must be skipped; got {cell}"


def check_an_empty_draw_names_every_gate_toll(tmp_path: Path, monkeypatch) -> None:
    """REJECT: a vocabulary none of whose cells is drawable. The throw must say how many
    fell to EACH gate -- the three tolls point at three different fixes (re-mine, widen
    the compass, change the metre), and a bare "no cell" names none of them."""
    _install(tmp_path, monkeypatch, [_THREE_QUAVERS, _DRONE])
    with pytest.raises(AssertionError) as e:
        draw_cell(brief=_Brief(), rng=random.Random(1), seats=lambda c: True)
    message = str(e.value)
    assert "do not divide the bar" in message and "no_repeat" in message, message
    assert "over-reach" in message, message


# --- the vocabulary file --------------------------------------------------------------------

def check_a_malformed_cell_fails_loud(tmp_path: Path, monkeypatch) -> None:
    """REJECT: a cell whose durations do not match its intervals. Silently zipping the two
    would drop the last note of every statement -- a wrong figure that still composes."""
    _install(tmp_path, monkeypatch, [([2, 2, 2], [_E, _E])])
    with pytest.raises(AssertionError, match="one duration per note"):
        draw_cell(brief=_Brief(), rng=random.Random(1))


def check_a_missing_vocabulary_names_the_fix(tmp_path: Path, monkeypatch) -> None:
    """REJECT: a `mined` genre whose slice was never mined. The message must name the
    command that produces the file, because the fix is a mining run, not a code change."""
    _install(tmp_path, monkeypatch, [_FOUR_QUAVERS])
    with pytest.raises(AssertionError, match="cell_vocabulary.yaml"):
        draw_cell(brief=_Brief(schedule_type="never_mined"), rng=random.Random(1))


def check_the_draw_is_deterministic_per_seed(tmp_path: Path, monkeypatch) -> None:
    """A005: the same seed draws the same cell, every time and in any process. REJECT: an
    unseeded shuffle would make a piece unreproducible, and the seat pass (which re-draws
    from the same stream) would no longer return the probe's own cell."""
    _install(tmp_path, monkeypatch, [_FOUR_QUAVERS, ([1, 1, 1], [_S, _S, _S, _S]),
                                     ([-2, -2, -2], [_Q, _Q, _Q, _Q])])
    for seed in (1000, 1001, 1002):
        first = draw_cell(brief=_Brief(seed=seed), rng=random.Random(seed))
        again = draw_cell(brief=_Brief(seed=seed), rng=random.Random(seed))
        assert first == again, f"seed {seed} drew two different cells: {first} vs {again}"


def check_different_seeds_draw_different_cells(tmp_path: Path, monkeypatch) -> None:
    """The positive-musical property this whole change exists for: across seeds the piece's
    IDENTITY must vary. REJECT: the generator-era draw returned one cell for every seed,
    which is what "every prelude sounds the same, despite rng" was."""
    _install(tmp_path, monkeypatch, [_FOUR_QUAVERS, ([1, 1, 1], [_S, _S, _S, _S]),
                                     ([-2, -2, -2], [_Q, _Q, _Q, _Q])])
    drawn = {draw_cell(brief=_Brief(seed=s), rng=random.Random(s)) for s in range(12)}
    assert len(drawn) >= 2, (
        f"twelve seeds over a three-cell vocabulary drew {len(drawn)} distinct cell(s) -- "
        f"the draw is not varying with the seed")
