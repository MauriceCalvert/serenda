"""The piece checker's PAIR INPUT (docs/Tier3_Design/nvoice_parts.md S8.2; S10.6 items 85-87; the parts core's K9a).

`check_piece` takes it by name: the scoring's formation at the final gate (`formation_scope`), `PAIR_DEFAULT` for
every scoring-free caller; the episode crossing gates call the detectors on their formation's `episode_scope`. The must-rejects are a missing input and a stand-in for one (the old `voice_bodies`
dict, None); a formation's scope refuses a voice it has no range or no body for. The formation fixtures are built
PAST the loader where the point is a value no shipped formation has (a reversed body order, other labels), so each
test proves the checker reads the formation rather than the voice index. The checker holds NO range of its own (S10.6
item 159, restated 2026-09-30: the subject sweep imports it and may not reach an instrument): PAIR_DEFAULT refuses a
voice its caller leaves unbounded, and a scoring-free caller that wants register judged states the default binding's
compass through `driver_capability.default_voice_ranges`, read from the data -- the organ's binding stood in for the
default one moves it, which a pitch literal would not.
"""
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction
from functools import partial

import pytest

from annotation.vocab import voice_full
import driver_capability
from checker import piece_checker
from checker import piece_checker_render as render
from checker.pair_scope import PAIR_DEFAULT, episode_scope, formation_scope
from checker.piece_checker_faults import PieceFault
from common.domain import Note
from common.domain_formation import Formation
from common.domain_formation_binding import FormationBinding
from common.formation_binding import load_default_binding, load_default_formation
from common.formation_load import load_formation
from driver_scoring import scoring_from_formation
from mix.consort_loader import load_consort_binding
from tests.formed_scoring import with_bodies_reversed
from tests.scoring_free_faults import scoring_free_faults

_METRE: tuple[int, int] = (4, 4)
_H: Fraction = Fraction(1, 2)
# Every voice's range, for a formation's scope, which has no default range.
_RANGES: dict[int, tuple[int, int]] = {0: (29, 89), 1: (29, 89)}
_check = piece_checker.check_piece
# A shipped consort on the default binding's formation whose compass is not the default binding's: the stand-in that
# tells a range read from the binding apart from a literal.
_OTHER_CONSORT: str = "organ"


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


def _union_compass(binding: FormationBinding) -> tuple[int, int]:
    """The union of *binding*'s voice compasses as the production scoring gives them (`scoring_from_formation`,
    `Scoring.voice_compass`): read from the instrument data, never restated."""
    compass: dict[int, tuple[int, int]] = scoring_from_formation(binding).voice_compass()
    return min(lo for lo, _ in compass.values()), max(hi for _, hi in compass.values())


def _default_compass() -> tuple[int, int]:
    """The default binding's union compass (data/formations/_defaults.yaml): the range
    `driver_capability.default_voice_ranges` bounds every voice by."""
    return _union_compass(load_default_binding(voice_count=len(load_default_formation().parts)))


@pytest.fixture
def other_default_binding(monkeypatch: pytest.MonkeyPatch) -> Iterator[FormationBinding]:
    """The `_OTHER_CONSORT` binding stood in for the default binding where `driver_capability` reads it, the cached
    default compass cleared before AND after, so neither the stand-in's range nor the real one leaks across tests."""
    other: FormationBinding = load_consort_binding(_OTHER_CONSORT, voice_count=len(load_default_formation().parts))

    def _stand_in(*, voice_count: int) -> FormationBinding:
        assert voice_count == len(other.formation.parts), (
            f"the pair scope asked the default binding for {voice_count} voices; the stand-in "
            f"{_OTHER_CONSORT!r} seats {len(other.formation.parts)}")
        return other

    monkeypatch.setattr(driver_capability, "load_default_binding", _stand_in)
    driver_capability._default_body_compass.cache_clear()
    yield other
    driver_capability._default_body_compass.cache_clear()


# --- PAIR_DEFAULT: what voice_bodies=None gave the scoring-free callers; the range is the caller's -----------------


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


def check_the_default_reads_the_caller_s_range() -> None:
    assert PAIR_DEFAULT.range_of(0, {0: (40, 70)}) == (40, 70)


@pytest.mark.parametrize("voice_ranges", [None, {0: (40, 70)}])
def check_the_default_refuses_a_voice_its_caller_leaves_unbounded(voice_ranges: dict | None) -> None:
    """MUST REJECT: the checker holds no instrument, so a voice with no range is refused by name, never judged
    against a default (item 159, restated)."""
    with pytest.raises(AssertionError, match="voice 3 has no range .* the checker holds no instrument"):
        PAIR_DEFAULT.range_of(3, voice_ranges)


def check_default_voice_ranges_bound_every_voice_by_the_default_binding_s_compass() -> None:
    """`driver_capability.default_voice_ranges`: every voice sounding, the default binding's compass, inclusive --
    its two extremes pass, a semitone beyond either is out of range."""
    low, high = _default_compass()
    inside = _line((low, low), 0) + _line((high, high), 2)
    outside = _line((low - 1, low - 1), 0) + _line((high + 1, high + 1), 2)
    assert driver_capability.default_voice_ranges(inside) == {0: (low, high), 2: (low, high)}
    assert not [f for f in scoring_free_faults(notes=inside, metre=_METRE) if f.kind == "range"]
    assert len([f for f in scoring_free_faults(notes=outside, metre=_METRE) if f.kind == "range"]) == 4


def check_default_voice_ranges_move_with_the_default_binding(other_default_binding: FormationBinding) -> None:
    """FALSIFIER (nvoice_parts.md S10.6 item 159): another consort's binding stood in for the default one moves the
    range `default_voice_ranges` bounds a voice by to that binding's compass; a pitch literal would not move."""
    other: tuple[int, int] = _union_compass(other_default_binding)
    assert other != _default_compass(), (
        f"fixture: {_OTHER_CONSORT!r}'s compass {other} must differ from the default binding's, or a literal passes")
    assert driver_capability.default_voice_ranges(_line((60, 60), 3)) == {3: other}


def check_the_entry_planner_keys_keep_index_orientation_and_rank_names() -> None:
    """The entry planner subtracts its seam baseline by (kind, onset, voices, detail) (entry_planner_build), so the
    default must keep the voices' index order and the rank words that key a crossing."""
    keys = [(f.kind, f.onset, f.voices, f.detail) for f in scoring_free_faults(notes=_crossed(), metre=_METRE)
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
    assert (scope.fusion_max_bars, scope.collision_max_beats, scope.labels) == (None,) * 3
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
