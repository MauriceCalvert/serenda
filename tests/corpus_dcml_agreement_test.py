"""tools/corpus/dcml_*: the DCML agreement tool's key arithmetic, repeat walk, alignment and stretches.

Falsifiers first (E007): a malformed numeral, a non-terminating repeat chain and a foreign melody
must be REFUSED (an assert, or an alignment that places nothing), and each alignment fixture is
built to fail the obvious wrong design -- one global shift cannot place a repeat our MIDI skips,
nor material it plays that the score does not mark (the BWV 806 Courante I / 809 Courante cases).

Every fixture is synthetic: the DCML corpus is external data and never in the repository.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "corpus"))
from dcml_agreement import _key_class, measure_stretches  # noqa: E402
from dcml_agreement_cli import _NAME  # noqa: E402
from dcml_align import align  # noqa: E402
from dcml_key_spell import fifths_to_pc, global_key, local_key  # noqa: E402
from dcml_movement_read import (DcmlEvent, DcmlLabel, DcmlMeasure, DcmlMovement,  # noqa: E402
                                played_order)

_BAR = Fraction(1)              # 4/4
_QUARTER = Fraction(1, 4)
_C_MAJOR = (0, False)


def _measures(nexts: dict[int, tuple[int, ...]]) -> dict[int, DcmlMeasure]:
    return {mc: DcmlMeasure(mc=mc, act_dur=_BAR, bar_len=_BAR, next=n) for mc, n in nexts.items()}


def _movement(nexts: dict[int, tuple[int, ...]], labels: tuple[DcmlLabel, ...] = ()) -> DcmlMovement:
    """Four quarter notes per measure, a pitch set no other measure shares."""
    notes = tuple(DcmlEvent(mc=mc, onset=j * _QUARTER, midi=48 + 4 * mc + j)
                  for mc in nexts for j in range(4))
    return DcmlMovement(name="synthetic", measures=_measures(nexts), notes=notes, labels=labels)


def _played(dcml: DcmlMovement, order: list[int], nudge: Fraction = Fraction(0)
            ) -> tuple[tuple[Fraction, int], ...]:
    """Our MIDI playing `order`, bar after bar from 0, every onset `nudge` late (humanised)."""
    return tuple((bar * _BAR + n.onset + nudge, n.midi)
                 for bar, mc in enumerate(order) for n in dcml.notes if n.mc == mc)


# A binary form: A = 1 2 (repeated), B = 3 4 (repeated).
_BINARY = {1: (2,), 2: (1, 3), 3: (4,), 4: (3, -1)}


class CheckKeySpell:
    def check_global_key_case_is_mode(self) -> None:
        assert global_key("A") == (9, False)
        assert global_key("c#") == (1, True)
        assert global_key("Eb") == (3, False)

    def check_minor_numerals_count_the_natural_minor(self) -> None:
        assert local_key("c", "VI") == (8, False)        # A-flat major
        assert local_key("c", "VII") == (10, False)      # B-flat major
        assert local_key("c", "#vii") == (11, True)      # b minor, the leading-tone degree

    def check_applied_key_reads_right_to_left(self) -> None:
        assert local_key("A", "VII/vi") == (4, False)    # vi of A = f# minor; its VII = E major
        assert local_key("C", "V/V") == (2, False)

    def check_fifths_to_pc(self) -> None:
        assert fifths_to_pc(9, 1) == 4                   # E, a fifth above A
        assert fifths_to_pc(0, -2) == 10                 # B-flat

    @pytest.mark.parametrize("numeral", ["X", "Vi", "", "bb", "IIX"])
    def check_malformed_numeral_is_refused(self, numeral: str) -> None:
        with pytest.raises(AssertionError):
            local_key("C", numeral)


class CheckPlayedOrder:
    def check_repeats_are_taken_once(self) -> None:
        assert played_order(_measures(_BINARY)) == [1, 2, 1, 2, 3, 4, 3, 4]

    def check_non_terminating_chain_is_refused(self) -> None:
        with pytest.raises(AssertionError):
            played_order(_measures({1: (2,), 2: (1,)}))


class CheckAlign:
    def check_repeats_played_and_humanised(self) -> None:
        dcml = _movement(_BINARY)
        al = align(dcml, _played(dcml, [1, 2, 1, 2, 3, 4, 3, 4], nudge=Fraction(1, 192)))
        assert (al.placed_share, al.recall, al.unplaced) == (1.0, 1.0, 0)
        assert [p.mc for p in al.placements] == [1, 2, 1, 2, 3, 4, 3, 4]

    def check_repeat_our_midi_skips_is_left_unplaced(self) -> None:
        dcml = _movement(_BINARY)
        al = align(dcml, _played(dcml, [1, 2, 3, 4]))
        assert al.placed_share == 1.0 and al.unplaced == 4
        assert [(p.mc, p.our_start) for p in al.placements] == [(1, 0), (2, 1), (3, 2), (4, 3)]

    def check_material_the_score_does_not_mark_is_leapt(self) -> None:
        dcml = _movement({1: (2,), 2: (3,), 3: (4,), 4: (-1,)})       # no repeat sign
        al = align(dcml, _played(dcml, [1, 2, 1, 2, 3, 4]))           # ... but the MIDI repeats A
        assert al.placed_share == 1.0
        assert [(p.mc, p.our_start) for p in al.placements] == [(1, 0), (2, 1), (3, 4), (4, 5)]

    def check_same_notes_in_another_order_place_nothing(self) -> None:
        """Every measure's pitches, reversed in time: the pitch content alone must not place it."""
        dcml = _movement(_BINARY)
        reversed_bars = tuple((bar * _BAR + (3 - j) * _QUARTER, 48 + 4 * mc + j)
                              for bar, mc in enumerate([1, 2, 3, 4]) for j in range(4))
        assert align(dcml, reversed_bars).placed_share == 0.0


class CheckStretches:
    def check_label_in_force_carries_over_the_bar_line(self) -> None:
        label = DcmlLabel(at=DcmlEvent(mc=1, onset=Fraction(1, 2), midi=-1), key=_C_MAJOR,
                          root_pc=7, bass_pc=7, chord_type="M", cadence="")
        stretches = measure_stretches(_movement({1: (2,), 2: (-1,)}, labels=(label,)))
        assert stretches[1] == [(Fraction(1, 2), _BAR, label)]
        assert stretches[2] == [(Fraction(0), _BAR, label)]

    def check_bare_phrase_mark_does_not_end_a_chord(self) -> None:
        chord = DcmlLabel(at=DcmlEvent(mc=1, onset=Fraction(0), midi=-1), key=_C_MAJOR,
                          root_pc=0, bass_pc=0, chord_type="M", cadence="")
        mark = DcmlLabel(at=DcmlEvent(mc=1, onset=Fraction(1, 2), midi=-1), key=_C_MAJOR,
                         root_pc=None, bass_pc=None, chord_type="", cadence="")
        stretches = measure_stretches(_movement({1: (-1,)}, labels=(chord, mark)))
        assert stretches[1] == [(Fraction(0), _BAR, chord)]


class CheckKeyClass:
    @pytest.mark.parametrize("theirs, mine, kind", [
        ((9, True), (9, True), "same"),
        ((9, True), (9, False), "parallel"),
        ((9, True), (0, False), "relative"),            # a minor / C major
        ((0, False), (9, True), "relative"),
        ((0, False), (7, False), "fifth"),
        ((0, False), (2, False), "other"),
        ((0, False), None, "none"),
    ])
    def check_classes(self, theirs: tuple[int, bool], mine: tuple[int, bool] | None,
                      kind: str) -> None:
        assert _key_class(theirs, mine) == kind


def check_a_dcml_name_names_its_catalogue_and_work() -> None:
    bwv, k = _NAME.fullmatch("BWV806_01_Prelude"), _NAME.fullmatch("K001")
    assert (bwv["catalog"], bwv["number"]) == ("BWV", "806")
    assert (k["catalog"], str(int(k["number"]))) == ("K", "1")
    # refused: no catalogue, or a title with no movement number
    assert _NAME.fullmatch("Hob001") is None and _NAME.fullmatch("BWV806_Prelude") is None
