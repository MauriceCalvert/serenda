"""The piece checker's PAIR INPUT (docs/Tier3_Design/nvoice_parts.md S8.2; S10.6 items 85-87; the parts core's K9a).

`check_piece` takes it by name: the scoring's formation at the final gate (`formation_scope`), `PAIR_DEFAULT` for
every scoring-free caller; the episode crossing gates call the detectors on their formation's `episode_scope`. The must-rejects are a missing input and a stand-in for one (the old `voice_bodies`
dict, None); a formation's scope refuses a voice it has no range or no body for. The formation fixtures are built
PAST the loader where the point is a value no shipped formation has (a reversed body order, other labels), so each
test proves the checker reads the formation rather than the voice index.
"""
from dataclasses import replace
from fractions import Fraction
from functools import partial

import pytest

from annotation.vocab import voice_full
from checker import piece_checker
from checker import piece_checker_render as render
from checker.pair_scope import PAIR_DEFAULT, episode_scope, formation_scope
from checker.piece_checker_faults import PieceFault
from common.domain import Note
from common.domain_formation import Formation
from common.formation_load import load_formation
from tests.formed_scoring import with_bodies_reversed

_METRE: tuple[int, int] = (4, 4)
_H: Fraction = Fraction(1, 2)
# Every voice's range, for a formation's scope, which has no default range.
_RANGES: dict[int, tuple[int, int]] = {0: (29, 89), 1: (29, 89)}
_check = piece_checker.check_piece


def _line(pitches: tuple[int, int], voice: int) -> list[Note]:
    return [Note(pitch=p, onset=i * _H, duration=_H, voice=voice, degree=1) for i, p in enumerate(pitches)]


def _crossed() -> list[Note]:
    """Voice 0 (C4 D4) sounding under voice 1 (E4 F4) for the whole bar."""
    return _line((60, 62), 0) + _line((64, 65), 1)


def _uncrossed() -> list[Note]:
    """Voice 0 (E4 F4) over voice 1 (C4 D4)."""
    return _line((64, 65), 0) + _line((60, 62), 1)


def _crossing_pairs(faults: list[PieceFault]) -> list[tuple[int, ...]]:
    return [f.voices for f in faults if f.kind == "voice_crossing"]


def _relabelled(formation: Formation, labels: tuple[str, ...]) -> Formation:
    return replace(formation, parts=tuple(replace(p, label=word) for p, word in zip(formation.parts, labels)))


# --- PAIR_DEFAULT: what voice_bodies=None and PIECE_DEFAULT_RANGE gave the scoring-free callers ------------------


def check_the_default_visits_every_pair_in_index_orientation() -> None:
    assert PAIR_DEFAULT.pairs([0, 1, 2]) == [(0, 1), (0, 2), (1, 2)]


def check_the_default_names_a_voice_by_its_rank_among_the_voices_present() -> None:
    names = PAIR_DEFAULT.names(present=(0, 2))
    assert (names.of(0), names.of(2), names.count) == ("soprano", "bass", 2)


def check_the_default_refuses_to_name_no_voice() -> None:
    """MUST REJECT: a rank is a place among the voices present, so a report with none present names nothing."""
    with pytest.raises(AssertionError, match="at least one voice"):
        PAIR_DEFAULT.names(present=())


def check_a_rank_word_refuses_present_voices_out_of_order() -> None:
    """MUST REJECT: the rank reads the present voices ascending (index 0 the top); (1, 0) would name voice 0 the
    bass."""
    with pytest.raises(AssertionError, match="ascending and unique"):
        voice_full(0, (1, 0))


def check_the_default_bounds_an_uncovered_voice_by_the_harpsichord_compass() -> None:
    assert PAIR_DEFAULT.range_of(3, {0: (40, 70)}) == (29, 89)
    assert PAIR_DEFAULT.range_of(3, None) == (29, 89)
    assert PAIR_DEFAULT.range_of(0, {0: (40, 70)}) == (40, 70)


def check_the_range_check_reads_the_default_range() -> None:
    """(29, 89) inclusive: F1 and F6 pass, E1 and F#6 are out of range."""
    inside = _line((29, 29), 0) + _line((89, 89), 1)
    outside = _line((28, 28), 0) + _line((90, 90), 1)
    assert not [f for f in _check(notes=inside, metre=_METRE, pairs=PAIR_DEFAULT) if f.kind == "range"]
    assert len([f for f in _check(notes=outside, metre=_METRE, pairs=PAIR_DEFAULT) if f.kind == "range"]) == 4


def check_the_entry_planner_keys_keep_index_orientation_and_rank_names() -> None:
    """The entry planner subtracts its seam baseline by (kind, onset, voices, detail) (entry_planner_build), so the
    default must keep the voices' index order and the rank words that key a crossing."""
    keys = [(f.kind, f.onset, f.voices, f.detail) for f in _check(notes=_crossed(), metre=_METRE, pairs=PAIR_DEFAULT)
            if f.kind == "voice_crossing"]
    assert keys == [("voice_crossing", Fraction(0), (0, 1),
                     "the soprano sounds below the bass from bar 1 to bar 2 "
                     "(unplanned crossing, L004; hand identity lost, #0015)")]


# --- the must-rejects: no pair input, or a stand-in for one --------------------------------------------------------


def check_a_missing_pair_input_is_refused() -> None:
    with pytest.raises(TypeError, match="pairs"):
        _check(notes=_crossed(), metre=_METRE)   # type: ignore[call-arg]


@pytest.mark.parametrize("stand_in", [None, {0: "keyboard", 1: "keyboard"}, "pair_default"],
                         ids=["None", "a voice_bodies dict", "a name"])
def check_a_pair_input_that_is_not_a_scope_is_refused(stand_in: object) -> None:
    with pytest.raises(AssertionError, match="must name the pair input"):
        _check(notes=_crossed(), metre=_METRE, pairs=stand_in)   # type: ignore[arg-type]


# --- a formation's scope ---------------------------------------------------------------------------------------------


def check_a_formation_visits_every_pair_of_one_body_not_only_the_adjacent() -> None:
    """keyboard_3_rh's top and bottom parts cross too: (0, 2) is checked, though `order_pairs()` has no row for it."""
    formation = load_formation("keyboard_3_rh")
    assert formation_scope(formation).pairs([0, 1, 2]) == [(0, 1), (0, 2), (1, 2)]
    assert (0, 2) not in formation.order_pairs()


def check_distinct_bodies_give_no_pair_and_a_keyboard_among_them_gives_its_hands() -> None:
    assert formation_scope(load_formation("trio_3")).pairs([0, 1, 2]) == []
    assert formation_scope(load_formation("duo_2")).pairs([0, 1]) == []
    assert formation_scope(load_formation("obbligato_1")).pairs([0, 1, 2]) == [(1, 2)]


def check_the_crossing_orientation_follows_the_body_order() -> None:
    """The same notes on the same two parts: with the keyboard's order as shipped, voice 0 under voice 1 is a crossing;
    with the body's order reversed, part 1 is the upper part, so that is the texture and voice 1 under voice 0 is
    the crossing, reported upper-first."""
    shipped = formation_scope(load_formation("keyboard_2"))
    flipped = formation_scope(with_bodies_reversed(load_formation("keyboard_2")))
    assert flipped.pairs([0, 1]) == [(1, 0)]
    run = partial(_check, metre=_METRE, voice_ranges=_RANGES)
    assert _crossing_pairs(run(notes=_crossed(), pairs=shipped)) == [(0, 1)]
    assert _crossing_pairs(run(notes=_crossed(), pairs=flipped)) == []
    assert _crossing_pairs(run(notes=_uncrossed(), pairs=flipped)) == [(1, 0)]
    assert _crossing_pairs(run(notes=_uncrossed(), pairs=shipped)) == []


def check_a_formation_names_its_parts_by_their_labels() -> None:
    """Labels no rank table holds reach the crossing's detail, the console line and the trace's names."""
    scope = formation_scope(_relabelled(load_formation("keyboard_2"), ("treble", "ground")))
    names = scope.names(present=(0, 1))
    assert (names.of(0), names.of(1), names.count) == ("treble", "ground", 2)
    [crossing] = [f for f in _check(notes=_crossed(), metre=_METRE, voice_ranges=_RANGES, pairs=scope)
                  if f.kind == "voice_crossing"]
    assert crossing.detail.startswith("the treble sounds below the ground from bar 1")
    assert render.line(fault=crossing, metre=_METRE, names=names).startswith(
        "bar 1: voice_crossing (treble and ground) -- ")


def check_a_formation_names_a_part_by_its_label_whichever_parts_sound() -> None:
    """The rank table names the lower of two SOUNDING voices `bass`; the formation names part 1 of keyboard_3_rh by
    its label, `alto`, whether or not part 2 sounds."""
    scope = formation_scope(load_formation("keyboard_3_rh"))
    assert scope.names(present=(0, 1)).of(1) == "alto"
    assert PAIR_DEFAULT.names(present=(0, 1)).of(1) == "bass"


def check_a_formation_refuses_a_voice_with_no_range() -> None:
    with pytest.raises(AssertionError, match="has no range"):
        _check(notes=_crossed(), metre=_METRE, voice_ranges={0: (29, 89)},
               pairs=formation_scope(load_formation("keyboard_2")))


def check_a_formation_refuses_a_sounding_voice_on_no_body() -> None:
    notes = _crossed() + _line((48, 50), 2)
    with pytest.raises(AssertionError, match="ride no body"):
        _check(notes=notes, metre=_METRE, voice_ranges={**_RANGES, 2: (29, 89)},
               pairs=formation_scope(load_formation("keyboard_2")))


def check_a_formation_refuses_to_name_a_voice_it_has_no_part_for() -> None:
    with pytest.raises(AssertionError, match="labels parts 0..1"):
        formation_scope(load_formation("keyboard_2")).names(present=(0, 2))


def check_a_scoring_with_no_formation_has_no_formation_scope() -> None:
    with pytest.raises(AssertionError, match="carries none"):
        formation_scope(None)


# --- the episode gates' scope (the parts core's K10, S10.6 item 126) --------------------------------------------------


def check_the_episode_gates_scope_pairs_the_parts_of_one_body() -> None:
    """obbligato_1: the solo is its own player, the two hands one keyboard -- so the only pair the episode gates
    visit is the keyboard's (1, 2); the solo against a hand is between players, and is never gated. Voices are
    named by RANK, as the gates' refusals read."""
    scope = episode_scope(load_formation("obbligato_1"))
    assert scope.pairs([0, 1, 2]) == [(1, 2)]
    assert scope.names(present=(0, 1, 2)).of(1) == "alto"


def check_the_episode_gates_scope_carries_no_range_and_no_bounds() -> None:
    """The gates visit no distinct pair and pass every voice's range, so the scope has neither (and reads no
    pair-relations file)."""
    scope = episode_scope(load_formation("duo_2"))
    assert (scope.default_range, scope.fusion_max_bars, scope.collision_max_beats, scope.labels) == (None,) * 4
    assert scope.pairs([0, 1]) == []


def check_the_episode_gates_scope_orients_a_pair_by_its_bodys_declared_order() -> None:
    """FALSIFIER: keyboard_2 with its body order read bottom to top seats part 1 above part 0, so the pair is
    visited as (1, 0) -- the upper first. An index-ordered scope would visit (0, 1) and flag the wrong crossing."""
    assert episode_scope(with_bodies_reversed(load_formation("keyboard_2"))).pairs([0, 1]) == [(1, 0)]
    assert episode_scope(load_formation("keyboard_2")).pairs([0, 1]) == [(0, 1)]


def check_the_episode_gates_scope_refuses_a_voice_on_no_body() -> None:
    """MUST REJECT: a sounding voice the formation has no part for."""
    with pytest.raises(AssertionError, match="ride no body"):
        episode_scope(load_formation("keyboard_2")).pairs([0, 1, 2])
