"""The peer's RHYTHMIC UNIT per span (his Q2 ruling, 2026-10-02; `planner.peer_rhythm_source`, `planner.peer_restate_
table`, `analysis.device.extract_peer_restate`).

A span's later bar whose restate coin falls restates the span's FIRST bar's draw (before the lift); every other bar
keeps its own draw; the lift still wins. The miner reads the peer's bar-to-bar restatement off the same bars the
weight profiles pool. Must-rejects: a restating bar before its unit or past the drawn bars; a metre-changing movement
or one under the pair floor states no rate; the loader refuses a missing artefact, a population under
HULL_MIN_POPULATION, a rate outside [0, 1] and a row with a stray field.
"""
from fractions import Fraction
from pathlib import Path

import pytest

from analysis.device.extract_peer_restate import MovementRestate, movement_restate
from analysis.device.peer_rhythm_types import NoteRow
from common.constants import HULL_MIN_POPULATION
from common.constants_two_voice_texture import MIN_TWO_VOICE_BARS
from common.domain import FigurationSpec, GestureCell
from planner.peer_restate_table import load_peer_restate
from planner.peer_rhythm_source import _span_grammar, stamp_peer_grammar

_RATES = (0.5, 0.5, 0.5, 0.5)
_COINS = ((0.1, 0.6, 0.3, 0.9), (0.5, 0.05, 0.95, 0.2), (0.9, 0.9, 0.1, 0.1))
_OWN = ((0, 2), (1, 3), (2, 3))     # each bar's own draw at rate 0.5


def _grammar(*, restating: frozenset[int], lift: frozenset[int] = frozenset(), unit_bar: int = 1) -> tuple:
    return _span_grammar(rates=_RATES, coins=_COINS, tilt=1.0, scale={}, handover=frozenset(), lift_bars=lift,
                         unit_bar=unit_bar, restating=restating).patterns


def check_no_restating_bar_keeps_every_bars_own_draw() -> None:
    assert _grammar(restating=frozenset()) == _OWN


def check_a_restating_bar_sounds_its_spans_first_bar() -> None:
    assert _grammar(restating=frozenset({3})) == (_OWN[0], _OWN[1], _OWN[0])
    assert _grammar(restating=frozenset({2, 3})) == (_OWN[0], _OWN[0], _OWN[0])


def check_the_unit_is_the_first_bars_draw_before_the_lift_and_the_lift_still_wins() -> None:
    every = (0, 1, 2, 3)
    assert _grammar(restating=frozenset({2}), lift=frozenset({1})) == (every, _OWN[0], _OWN[2])
    assert _grammar(restating=frozenset({2, 3}), lift=frozenset({3})) == (_OWN[0], _OWN[0], every)


@pytest.mark.parametrize("restating, unit_bar", [(frozenset({1}), 1), (frozenset({2}), 2), (frozenset({4}), 1)])
def check_a_restating_bar_outside_its_span_refuses(restating: frozenset[int], unit_bar: int) -> None:
    with pytest.raises(AssertionError, match="restating bars"):
        _grammar(restating=restating, unit_bar=unit_bar)


# ---- the mine -----------------------------------------------------------------------------------------------------

def _bar(bar: int, peer: tuple[int, ...]) -> list[NoteRow]:
    """A 4/4 bar: the figure (actuator 0) on all 16 sixteenths, the peer (actuator 1) on *peer*'s slots."""
    def row(act: int, slot: int) -> NoteRow:
        return NoteRow(actuator=act, bar=bar, beat=1 + slot / 4, offset=Fraction(bar - 1) + Fraction(slot, 16))
    return [row(0, s) for s in range(16)] + [row(1, s) for s in peer]


def _meta(**over: object) -> dict:
    return {"time_num": 4, "time_den": 4, "metre_changes": False, "catalog_number": "999", "ordinal": 1, **over}


def check_the_mine_reads_the_peers_restatement_bar_to_bar() -> None:
    bars = MIN_TWO_VOICE_BARS + 1
    same = [n for b in range(1, bars + 1) for n in _bar(b, (0, 8))]
    alternating = [n for b in range(1, bars + 1) for n in _bar(b, (0, 8) if b % 2 else (0, 4, 12))]
    assert movement_restate(rows=same, meta=_meta()) == MovementRestate("999", 1, bars - 1, 1.0)
    assert movement_restate(rows=alternating, meta=_meta()).restate == 0.0


def check_the_mine_states_no_rate_for_an_unstable_metre_or_too_few_pairs() -> None:
    rows = [n for b in range(1, MIN_TWO_VOICE_BARS + 2) for n in _bar(b, (0, 8))]
    assert isinstance(movement_restate(rows=rows, meta=_meta(metre_changes=True)), str)
    assert isinstance(movement_restate(rows=rows, meta=_meta(time_num=1)), str)
    assert isinstance(movement_restate(rows=rows, meta=_meta(time_num=None)), str)
    short = [n for b in range(1, MIN_TWO_VOICE_BARS) for n in _bar(b, (0, 8))]
    assert isinstance(movement_restate(rows=short, meta=_meta()), str)


# ---- the loader ---------------------------------------------------------------------------------------------------

_STAMP = '{"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@2026-09-29T22:20:21"]}'


def _artefact(tmp_path: Path, rows: list[str]) -> Path:
    path = tmp_path / "peer_restate.yaml"
    path.write_text("meta:\n  corpus: " + _STAMP + "\nrestate_population:\n" + "".join(f"  - {r}\n" for r in rows),
                    encoding="utf-8")
    return path


def _row(rate: object, extra: str = "", pairs: int = 20) -> str:
    return f"{{catalog_number: '1', ordinal: 1, pairs: {pairs}, restate: {rate}{extra}}}"


def check_the_loader_reads_a_valid_population_ascending(tmp_path: Path) -> None:
    rates = [round(0.9 - i * 0.05, 2) for i in range(HULL_MIN_POPULATION)]
    assert load_peer_restate(path=_artefact(tmp_path, [_row(r) for r in rates])) == tuple(sorted(rates))


@pytest.mark.parametrize("rows", [
    [_row(0.3)] * (HULL_MIN_POPULATION - 1),                          # too small a population
    [_row(1.2)] + [_row(0.3)] * HULL_MIN_POPULATION,                  # a rate outside [0, 1]
    [_row(0.3, ", title: 'x'")] + [_row(0.3)] * HULL_MIN_POPULATION,  # a stray field
    [_row(0.3, pairs=MIN_TWO_VOICE_BARS - 1)] + [_row(0.3)] * HULL_MIN_POPULATION,  # under the mine's pair floor
])
def check_the_loader_refuses_an_untrustworthy_artefact(tmp_path: Path, rows: list[str]) -> None:
    with pytest.raises(AssertionError):
        load_peer_restate(path=_artefact(tmp_path, rows))


def _stamped(tmp_path: Path, *, rate: float, bars: int) -> tuple:
    """The peer patterns a 4/4 dialogue span of *bars* bars draws where every movement's rate is *rate*."""
    cell = GestureCell(intervals=(1, 1, -1, 2, -2, 1, -1), durations=(Fraction(1, 16),) * 8)
    span = FigurationSpec(start_bar=1, bars=bars, from_key="C", progression=(1,) * bars,
                          figure_family="spun_dialogue", lead_part=0, spun_cell=cell, elaborate=True)
    (tmp_path / str(rate)).mkdir()
    path = _artefact(tmp_path / str(rate), [_row(rate)] * HULL_MIN_POPULATION)
    return stamp_peer_grammar(spans=[span], seed=5, metre=(4, 4), total_bars=bars,
                              restate_path=path)[0].peer_grammar.patterns


def check_the_stamp_restates_at_its_drawn_rate(tmp_path: Path) -> None:
    """Rate 1: every later bar of the span sounds its first bar. Rate 0: today's every-bar draw, which differs."""
    always, never = _stamped(tmp_path, rate=1.0, bars=4), _stamped(tmp_path, rate=0.0, bars=4)
    assert always == (never[0],) * 4
    assert len(set(never)) > 1, "the fixture's own draw must differ bar to bar, or the check is vacuous"


def check_a_one_bar_span_never_restates(tmp_path: Path) -> None:
    assert _stamped(tmp_path, rate=1.0, bars=1) == _stamped(tmp_path, rate=0.0, bars=1)


def check_the_loader_refuses_a_missing_artefact(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="not found"):
        load_peer_restate(path=tmp_path / "absent.yaml")


def check_the_loader_refuses_an_unstamped_artefact(tmp_path: Path) -> None:
    path = tmp_path / "peer_restate.yaml"
    path.write_text("restate_population:\n" + "".join(f"  - {_row(0.3)}\n" for _ in range(HULL_MIN_POPULATION)),
                    encoding="utf-8")
    with pytest.raises(AssertionError, match="corpus stamp"):
        load_peer_restate(path=path)


def check_a_span_outside_the_drawn_bars_refuses(tmp_path: Path) -> None:
    cell = GestureCell(intervals=(1, 1, -1, 2, -2, 1, -1), durations=(Fraction(1, 16),) * 8)
    span = FigurationSpec(start_bar=3, bars=4, from_key="C", progression=(1,) * 4, figure_family="spun_dialogue",
                          lead_part=0, spun_cell=cell, elaborate=True)
    path = _artefact(tmp_path, [_row(0.5)] * HULL_MIN_POPULATION)
    with pytest.raises(AssertionError, match="outside the piece's"):
        stamp_peer_grammar(spans=[span], seed=5, metre=(4, 4), total_bars=5, restate_path=path)
