"""F3, a hand's carry across a companion turn (figure_memory.md sec 2.1): the owner changes on texture_2v's own
clock, OWN / OUTGOING / SOUNDING at each, the registered decision, and the reproduction against clock.yaml -- each
shown REFUSING what it must refuse (E007).

No corpus: pieces are built on texture_2v's own path (`nvoice_stream_read.stream_of` per actuator, then
`nvoice_piece._assemble`, as `nvoice_select_streams` does) from hand-written notes whose answers are known. The
F7 tests build their pieces with `piece_rows` / `texture_piece` from here.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Sequence

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_corpus as fc                  # noqa: E402
import figure_memory_f3_hand_carry as f3           # noqa: E402
import figure_memory_registration as fr            # noqa: E402
import nvoice_corpus as nc                         # noqa: E402
import texture_grammar_clock as clk                # noqa: E402
from figure_memory_item import Corpus, ItemCheck, ItemResult   # noqa: E402

PPQ = 480
WHOLE = 4 * PPQ
KEY = nc.MovementKey("BWV", "9001", 1)
SIXTEENTHS = 16
RULE = {"stands_iff": fr.F3_RULES[0], "otherwise": fr.F3_OTHERWISE[0], "as_written": "the rule"}
Bar = tuple[str, int, int]      # ("run", first, last) | ("held", pitch, 0) | ("rest", 0, 0), one 4/4 bar


def piece_rows(bars: Sequence[Bar]) -> list[nc.TickNote]:
    """One actuator's notes: a RUN is sixteen sixteenths (first pitch, then the first repeated, the last pitch
    last), HELD one whole note, REST nothing."""
    out: list[nc.TickNote] = []
    for b, (kind, first, last) in enumerate(bars):
        notes = ([(b + i / SIXTEENTHS, 1 / SIXTEENTHS, last if i == SIXTEENTHS - 1 else first) for i in range(SIXTEENTHS)]
                 if kind == "run" else [(float(b), 1.0, first)] if kind == "held" else [])
        out += [nc.TickNote(o, round(o * WHOLE), round((o + d) * WHOLE), p, b + 1) for o, d, p in notes]
    return out


def texture_piece(top: Sequence[Bar], bass: Sequence[Bar], key: nc.MovementKey = KEY) -> nc.NVoicePiece:
    """A 2-voice piece on texture_2v's path, actuator 1 the top and 2 the bass."""
    streams = [nc.stream_of(1, piece_rows(top), PPQ), nc.stream_of(2, piece_rows(bass), PPQ)]
    piece, _, _ = nc._assemble(key, 0, nc.FAMILY_STREAMS, (4, 4), streams)
    return piece


# bar:           1               2               3               4
TOP = [("run", 72, 76), ("held", 79, 0), ("held", 77, 0), ("run", 74, 70)]
BASS = [("held", 48, 0), ("run", 50, 55), ("run", 52, 57), ("held", 45, 0)]


def check_owner_changes_are_adjacent_lone_turns() -> None:
    piece = texture_piece(TOP, BASS)
    assert clk.runner_states(piece) == [(0,), (1,), (1,), (0,)]
    changes = f3.owner_changes(piece)
    assert [(c.outgoing.owner, c.incoming.owner, c.incoming.start) for c in changes] == [(0, 1, 1), (1, 0, 3)]


@pytest.mark.parametrize("top,bass,middle", [
    ([("run", 72, 72), ("run", 72, 72), ("held", 72, 0)], [("held", 48, 0), ("run", 50, 50), ("run", 50, 50)], (0, 1)),
    ([("run", 72, 72), ("held", 72, 0), ("held", 72, 0)], [("held", 48, 0), ("held", 48, 0), ("run", 50, 50)], ()),
], ids=["both_run", "none_runs"])
def check_owner_change_refused_across_a_non_lone_bar(top: list[Bar], bass: list[Bar], middle: tuple[int, ...]) -> None:
    """A bar in which both run, or neither, resets the clock's chain: top then bass is no change across it."""
    piece = texture_piece(top, bass)
    assert clk.runner_states(piece) == [(0,), middle, (1,)]
    assert f3.owner_changes(piece) == ()


def check_hand_carry_reads_own_outgoing_and_sounding() -> None:
    piece = texture_piece(TOP, BASS)
    into_bass, into_top = (f3.hand_carry(piece, c) for c in f3.owner_changes(piece))
    assert into_top == {"movement": ["BWV", "9001", 1], "bar": 4, "incoming": "top", "outgoing": "bass", "first": 74,
                        "outgoing_last": 57, "outgoing_move": 17, "own_last": 76, "own_bar": 1, "own": 2,
                        "sounding_last": 77, "sounding": 3}
    assert into_bass["own"] is None and into_bass["own_bar"] is None, "the bass never ran before bar 2: no OWN"
    assert (into_bass["outgoing_move"], into_bass["sounding"]) == (26, 2)


def check_hand_carry_refuses_a_bar_that_is_no_owner_change() -> None:
    piece = texture_piece(TOP, BASS)
    fake = f3.OwnerChange(outgoing=clk.Turn(0, 0, 1), incoming=clk.Turn(1, 3, 1))   # the bass does not run in bar 4
    with pytest.raises(AssertionError, match="no owner change"):
        f3.hand_carry(piece, fake)


def _rows(pairs: Sequence[tuple[int | None, int]]) -> list[dict[str, object]]:
    return [{"own": own, "outgoing_move": out} for own, out in pairs]


def check_decision_stands_when_own_median_is_below() -> None:
    record, check = f3.decision(_rows([(2, 17), (5, 12), (None, 30)]), RULE)
    assert check.ok and not check.stop and record["stands"] and record["changes"] == 2
    assert (record["own_median"], record["outgoing_median"]) == (3.5, 14.5)


@pytest.mark.parametrize("pairs", [[(17, 2), (12, 5)], [(9, 9), (4, 4)]], ids=["above", "equal"])
def check_decision_fails_unless_own_is_strictly_below_and_never_stops_the_run(pairs: list[tuple[int, int]]) -> None:
    """A design stop for M1.1: OWN's median not below OUTGOING's fails the rule. The check is REPORTED, never a stop
    of M1.0 (only F1's and F4's reproductions are), so the number that refutes S3.1 is still committed."""
    record, check = f3.decision(_rows(pairs), RULE)
    assert not check.ok and not check.stop and not record["stands"]
    assert "design stop" in check.detail


def check_decision_refuses_no_own_at_all() -> None:
    with pytest.raises(AssertionError, match="cannot be read"):
        f3.decision(_rows([(None, 5), (None, 9)]), RULE)


@pytest.mark.parametrize("field,value", [("stands_iff", "own_mean_below_outgoing_mean"), ("otherwise", "report")])
def check_decision_refuses_a_rule_it_does_not_implement(field: str, value: str) -> None:
    with pytest.raises(AssertionError, match="implements"):
        f3.decision(_rows([(2, 17)]), {**RULE, field: value})


def _clock(tmp_path: Path, body: object) -> Path:
    path = tmp_path / "clock.yaml"
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    return path


def check_committed_changes_reads_the_population_rows(tmp_path: Path) -> None:
    body = {"prel2fig": {"per_piece": [{"movement": "BWV 846.1", "changes": 3, "pairs": 9}]}}
    assert f3.committed_changes(_clock(tmp_path, body), "prel2fig") == {"BWV 846.1": 3}


@pytest.mark.parametrize("body", [
    {"motion2": {"per_piece": [{"movement": "BWV 846.1", "changes": 3}]}},
    {"prel2fig": {"per_piece": []}},
    {"prel2fig": {"per_piece": [{"movement": "BWV 846.1", "changes": "3"}]}},
    {"prel2fig": {"per_piece": [{"movement": "BWV 846.1"}]}},
    {"prel2fig": ["BWV 846.1"]},
    ["prel2fig"],
], ids=["population_absent", "no_rows", "changes_not_a_count", "changes_missing", "block_not_a_mapping", "not_a_mapping"])
def check_committed_changes_refuses_a_faulty_clock(tmp_path: Path, body: object) -> None:
    with pytest.raises(AssertionError, match="per_piece"):
        f3.committed_changes(_clock(tmp_path, body), "prel2fig")


def check_committed_changes_refuses_a_missing_file_and_a_repeated_movement(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="missing"):
        f3.committed_changes(tmp_path / "clock.yaml", "prel2fig")
    rows = [{"movement": "BWV 846.1", "changes": 3}, {"movement": "BWV 846.1", "changes": 3}]
    with pytest.raises(AssertionError, match="twice"):
        f3.committed_changes(_clock(tmp_path, {"prel2fig": {"per_piece": rows}}), "prel2fig")


def check_reproduction_passes_only_piece_for_piece() -> None:
    assert f3.reproduction("r", {"a": 2, "b": 1}, {"a": 2, "b": 1}).ok
    swapped = f3.reproduction("r", {"a": 1, "b": 2}, {"a": 2, "b": 1})    # same total, wrong pieces
    missing = f3.reproduction("r", {"a": 2}, {"a": 2, "b": 0})
    assert not swapped.ok and swapped.stop and "'a': [1, 2]" in swapped.detail
    assert not missing.ok and "'b': [None, 0]" in missing.detail


def _corpus(read: fc.PopulationRead) -> Corpus:
    return Corpus(conn=sqlite3.connect(":memory:"), db_path=":memory:", refusals={read.name: frozenset(read.refusing)},
                  read={read.name: read})


def _fm(key: nc.MovementKey) -> fc.FmMovement:
    return fc.FmMovement(key=key, movement_id=0, metre=(4, 4), bar_len=1.0, n_bars=4, actuators=())


def check_texture_pieces_refuses_a_member_the_shared_reader_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    other = nc.MovementKey("BWV", "9002", 1)
    monkeypatch.setattr(nc, "load_population", lambda conn, pop: (texture_piece(TOP, BASS), texture_piece(TOP, BASS, other)))
    read = fc.PopulationRead(name="prel2fig", refusing=("metre_change",), movements=(_fm(KEY),),
                             refused=(fc.Refused(other, ("metre_change: 1 tMovementMetre row(s)",)),))
    with pytest.raises(AssertionError, match="refusal record"):
        f3.texture_pieces(_corpus(read), "prel2fig")


def check_measure_stages_plain_yaml(monkeypatch: pytest.MonkeyPatch) -> None:
    """The artefact is plain YAML: no tuple, no shared object a dump would anchor (`&id001`)."""
    counts = {"members": 1, "read": 1, "refusing": [], "refused": []}
    monkeypatch.setattr(f3, "texture_pieces", lambda corpus, name: ((texture_piece(TOP, BASS),), counts))
    monkeypatch.setattr(f3, "reproduced", lambda name, pieces: ItemCheck("r", True, "stub", True))
    registration = {"populations": {"read": "prel2fig"}, "decision_rule": RULE,
                    "context": {"value": "3.5 st against 17.0 st", "source": "s", "reading": "r"}}
    result = f3.measure(corpus=None, registration=registration)
    assert isinstance(result, ItemResult) and result.checks[1].ok
    text = yaml.safe_dump(result.artefact, sort_keys=False)
    assert "&id" not in text and yaml.safe_load(text) == result.artefact
    assert result.artefact["summary"]["without_own"] == [{"movement": ["BWV", "9001", 1], "bar": 2}]
