"""Falsifiable checks for the episode read (`analysis.form.episode_material`).

The claims that must not drift: a quotation is an EXACT contiguous directed-interval window
(so a transposed quotation is found and a diatonically adjusted one is not -- which is why
`free` is an upper bound and the artefact says so); `MATERIAL`'s order is the answer's
precedence; a HELD beat needs one voice holding AND the other attacking, or a homophonic
bar would read as a release; and MIRRORED compares duration multisets, not note counts.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.form.episode_material import (MATERIAL, intervals, material_of, read_episode)

_HEAD: tuple[int, ...] = (2, 2, 1, -1, -2)
_TAIL: tuple[int, ...] = (5, -3, 4)
_CS: tuple[int, ...] = (-1, -1, -1, -1)
_MATERIAL: dict[str, tuple[int, ...]] = {"head": _HEAD, "tail": _TAIL, "countersubject": _CS}


def _line(start: Fraction, steps: tuple[int, ...], *, midi: int = 60,
          note: Fraction = Fraction(1, 8)) -> list[tuple[Fraction, Fraction, int]]:
    """A voice walking `steps` from `midi`, one quaver per note."""
    pitches = [midi]
    for step in steps:
        pitches.append(pitches[-1] + step)
    return [(start + note * n, note, pitch) for n, pitch in enumerate(pitches)]


def check_intervals_are_directed_and_in_semitones() -> None:
    assert intervals(_line(Fraction(0), (2, -3))) == (2, -3)
    assert intervals([]) == ()


def check_a_quotation_is_found_anywhere_in_the_line_and_at_any_transposition() -> None:
    line = intervals(_line(Fraction(0), (7,) + _TAIL + (-4,), midi=48))
    assert material_of(line=line, material=_MATERIAL) == "tail"


def check_the_material_order_is_the_answers_precedence() -> None:
    """A voice carrying the whole subject reads as its head, not arbitrarily as its tail."""
    whole = intervals(_line(Fraction(0), _HEAD + _TAIL))
    assert material_of(line=whole, material=_MATERIAL) == "head"
    assert MATERIAL == ("head", "tail", "countersubject", "free")


def check_a_line_quoting_nothing_is_free() -> None:
    assert material_of(line=(3, 3, 3, 3), material=_MATERIAL) == "free"


def check_a_motif_too_short_to_state_a_quotation_never_matches() -> None:
    """Two intervals is a turn of phrase; matching on it would make everything a quotation."""
    assert material_of(line=(2, 2, 9, 9), material={"head": (2, 2), "tail": _TAIL,
                                                    "countersubject": _CS}) == "free"


def check_material_of_refuses_an_incomplete_material_map() -> None:
    with pytest.raises(AssertionError):
        material_of(line=(1, 2, 3), material={"head": _HEAD})


def check_an_episode_reports_each_voices_material_apart() -> None:
    upper = _line(Fraction(0), _TAIL + (1, 1), midi=72)
    lower = _line(Fraction(0), (3, 3, 3, 3, 3), midi=48)
    got = read_episode(span=(Fraction(0), Fraction(1)), voices=(upper, lower),
                       material=_MATERIAL, runs=(), metre=(4, 4))
    assert (got.upper, got.lower) == ("tail", "free")
    assert got.bars == Fraction(1)


def check_mirrored_counts_bars_whose_voices_share_a_duration_multiset() -> None:
    same = _line(Fraction(0), (1,) * 7, midi=60)
    got = read_episode(span=(Fraction(0), Fraction(1)), voices=(same, list(same)),
                       material=_MATERIAL, runs=(), metre=(4, 4))
    assert (got.mirrored_bars, got.bars_counted) == (1, 1)
    slower = [(Fraction(0), Fraction(1, 2), 48), (Fraction(1, 2), Fraction(1, 2), 50)]
    got = read_episode(span=(Fraction(0), Fraction(1)), voices=(same, slower),
                       material=_MATERIAL, runs=(), metre=(4, 4))
    assert (got.mirrored_bars, got.bars_counted) == (0, 1)


def check_held_needs_one_voice_holding_and_the_other_attacking() -> None:
    holding = [(Fraction(0), Fraction(1), 72)]
    moving = _line(Fraction(0), (1,) * 7, midi=48)
    got = read_episode(span=(Fraction(0), Fraction(1)), voices=(holding, moving),
                       material=_MATERIAL, runs=(), metre=(4, 4))
    assert got.held and got.held_beats == 4 and got.beats_counted == 4


def check_a_homophonic_bar_is_not_a_release() -> None:
    """Both voices hold: nothing attacks under the held note, so nothing is released."""
    both = [(Fraction(0), Fraction(1), 72)]
    got = read_episode(span=(Fraction(0), Fraction(1)),
                       voices=(both, [(Fraction(0), Fraction(1), 48)]),
                       material=_MATERIAL, runs=(), metre=(4, 4))
    assert not got.held and got.held_beats == 0


def check_the_bass_step_out_of_a_held_beat_is_signed_semitones() -> None:
    """The bass must actually MOVE: a note half a bar long is itself holding, so the two
    voices would be holding together and nothing would be released."""
    holding = [(Fraction(0), Fraction(1), 72)]
    moving = [(Fraction(n, 4), Fraction(1, 4), midi)
              for n, midi in enumerate((48, 47, 45, 44))]
    got = read_episode(span=(Fraction(0), Fraction(1)), voices=(holding, moving),
                       material=_MATERIAL, runs=(), metre=(2, 2))
    assert got.held_beats == 2 and got.held_bass_steps == (-1, -1)


def check_in_sequence_is_true_when_any_bar_of_the_episode_is_inside_a_run() -> None:
    line = _line(Fraction(0), (1,) * 7, midi=60)
    span = (Fraction(2), Fraction(4))
    voices = (_line(Fraction(2), (1,) * 7), _line(Fraction(2), (1,) * 7, midi=48))
    inside = read_episode(span=span, voices=voices, material=_MATERIAL,
                          runs=((4, 3, -1),), metre=(4, 4))
    outside = read_episode(span=span, voices=voices, material=_MATERIAL,
                           runs=((9, 3, -1),), metre=(4, 4))
    assert inside.in_sequence and not outside.in_sequence
    assert line


def check_an_empty_span_or_a_numerator_of_one_is_refused() -> None:
    line = _line(Fraction(0), (1, 1, 1))
    with pytest.raises(AssertionError):
        read_episode(span=(Fraction(1), Fraction(1)), voices=(line, line),
                     material=_MATERIAL, runs=(), metre=(4, 4))
    with pytest.raises(AssertionError):
        read_episode(span=(Fraction(0), Fraction(1)), voices=(line, line),
                     material=_MATERIAL, runs=(), metre=(1, 4))
