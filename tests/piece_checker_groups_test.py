"""The checker's groups: a narrowed read returns exactly what the whole check reports for those kinds.

The surfaces are seeded random three-voice lines (test scaffolding, not musical output): dense enough that most
fault kinds fire, so an undeclared kind or a group that depends on another's run would show.
"""
from __future__ import annotations

import random
from fractions import Fraction

import pytest

from checker.pair_scope import PAIR_DEFAULT
from checker import piece_checker, piece_checker_groups as groups
from common.constants_piece import PIECE_FAULT_KINDS
from common.domain import Note
from common.testing.dto_builders import a_note
from weave.weave_gate import WEAVE_HARD_KINDS

_METRE: tuple[int, int] = (4, 4)
_COMPASS: dict[int, tuple[int, int]] = {0: (48, 84), 1: (40, 79), 2: (28, 67)}
_STEPS: tuple[Fraction, ...] = (Fraction(1, 16), Fraction(1, 8), Fraction(1, 4), Fraction(3, 8), Fraction(1, 2))


def _surface(seed: int) -> list[Note]:
    rng = random.Random(seed)
    notes: list[Note] = []
    for voice, (low, high) in _COMPASS.items():
        at, pitch = Fraction(0), rng.randint(low + 6, high - 6)
        while at < 8:
            length = rng.choice(_STEPS)
            notes.append(a_note(pitch=pitch, onset=at, duration=length, voice=voice))
            at += length
            pitch = max(low - 4, min(high + 4, pitch + rng.choice((-7, -5, -2, -1, 0, 1, 2, 5, 7, 12))))
    return notes


def _check(notes: list[Note], kinds: frozenset[str] | None):
    return piece_checker.check_piece(notes=notes, metre=_METRE, voice_ranges=_COMPASS, pairs=PAIR_DEFAULT, kinds=kinds)


def _key(faults) -> list[tuple]:
    return [(f.onset, f.kind, f.voices, f.detail, f.severity) for f in faults]


@pytest.mark.parametrize("seed", range(8))
def check_the_weave_gate_read_is_the_whole_check_filtered_to_its_kinds(seed: int) -> None:
    notes = _surface(seed)
    full = [f for f in _check(notes, None) if f.kind in WEAVE_HARD_KINDS]
    assert full, "the surface must fault in a gate kind, or the comparison is vacuous"
    assert _key(_check(notes, frozenset(WEAVE_HARD_KINDS))) == _key(full)


@pytest.mark.parametrize("group", groups.GROUPS, ids=lambda g: g.name)
def check_each_group_alone_reports_what_the_whole_check_reports_for_its_kinds(group) -> None:
    for seed in range(3):
        notes = _surface(seed)
        full = [f for f in _check(notes, None) if f.kind in group.kinds]
        assert _key(_check(notes, group.kinds)) == _key(full), group.name


def check_a_narrowed_read_runs_only_the_groups_that_can_emit_its_kinds(monkeypatch) -> None:
    seen: list[str] = []
    wrapped = tuple(groups.CheckGroup(name=g.name, kinds=g.kinds,
                                      run=lambda c, g=g: seen.append(g.name) or g.run(c)) for g in groups.GROUPS)
    monkeypatch.setattr(groups, "GROUPS", wrapped)
    groups.run_groups(inputs=_inputs(_surface(0)), kinds=frozenset({"parallel_perfect"}))
    assert seen == ["parallel_perfects"], seen


def _inputs(notes: list[Note]) -> groups.CheckInputs:
    from checker.piece_checker_timeline import _split_by_voice
    from theory.voice_line import voice_members
    return groups.CheckInputs(notes=notes, metre=_METRE, by_voice=_split_by_voice(notes=notes),
                              members=voice_members(notes=notes), pairs=PAIR_DEFAULT, voice_ranges=_COMPASS)


def check_a_group_that_emits_an_undeclared_kind_is_refused(monkeypatch) -> None:
    # MUST-REJECT: a wrong declaration would silently drop a fault from a narrowed read.
    notes = _surface(0)
    first = _check(notes, None)[0]
    liar = groups.CheckGroup(name="liar", kinds=frozenset({"never_a_kind"}), run=lambda c: [first])
    monkeypatch.setattr(groups, "GROUPS", (liar,))
    with pytest.raises(AssertionError, match="does not declare"):
        groups.run_groups(inputs=_inputs(notes), kinds=None)


def check_every_declared_kind_is_a_piece_fault_kind() -> None:
    declared = frozenset().union(*(g.kinds for g in groups.GROUPS))
    assert declared <= PIECE_FAULT_KINDS


def check_a_literal_loop_is_read_by_the_narrowed_gate_as_by_the_whole_check() -> None:
    cell = [(60, 0, 1), (64, 1, 1), (67, 2, 1), (72, 3, 1)]
    notes = [a_note(pitch=p + 12 * v, onset=Fraction(4 * bar + o), duration=Fraction(d), voice=v)
             for bar in range(6) for p, o, d in cell for v in (0, 1)]
    full = [f for f in _check(notes, None) if f.kind in WEAVE_HARD_KINDS]
    assert any(f.kind == "literal_repeat" for f in full), "the loop must fire literal_repeat"
    assert _key(_check(notes, frozenset(WEAVE_HARD_KINDS))) == _key(full)
