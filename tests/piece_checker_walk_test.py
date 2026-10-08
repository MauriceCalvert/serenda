"""The checker's O(n) sounding walk names exactly the note the linear scan names (finding #0376).

`_sounding_index_walk` replaced the per-offset `_note_index_at` / `_note_sounding_at` rescans in the
exposed-second, exposed-second-over-sustain, strong-beat-dissonance and masked-resolution checks, which
made `check_piece` O(n^2) in the notes it gates. At every offset it must name the same note, so every
check returns the same faults. Proved WITHIN a run (E008 permits reproducibility; nothing is compared
with stored output): the whole checker runs on the same surfaces as built and again with the walk
replaced by the linear scan, and the fault lists must be equal.

REJECT halves (E007): a walk that names the wrong note must change the faults (the equality can fail),
and the surfaces must raise all four refactored kinds, W4's `beat_octaves` and the metric class's
`metric_parallels` (an equality over fault-free surfaces proves nothing). The grid walk
(`grid_verticals_for_pair`) is the walk's newest consumer: it samples each pair on the metre's BEATS
and their first SUBDIVISIONS rather than its attacks, and authored shapes below make both of its
kinds fire, so the linear-scan equality covers it too. A beat where one voice rests yields no vertical.
"""
from fractions import Fraction

import pytest

from checker import piece_checker_timeline as timeline

from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults
from checker.piece_checker_beat_octaves import grid_verticals_for_pair
from checker.piece_checker_timeline import (
    _note_index_at,
    _pair_vertical_indices,
    _sounding_index_walk,
    _split_by_voice,
)
from common.domain import Note
from weave.weave_complex import example_a, example_b, example_c
from weave.weave_example_a import example_a_woven
from weave.weave_example_b import example_b_woven
from weave.weave_example_c import example_c_woven
from weave.weave_note import to_notes

_METRE: tuple[int, int] = (4, 4)
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)
_E: Fraction = Fraction(1, 8)
_REFACTORED_KINDS: frozenset[str] = frozenset({
    "exposed_second_over_sustain", "exposed_second", "unprepared_dissonance", "masked_resolution",
    "beat_octaves", "metric_parallels"})


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def _shapes() -> list[list[Note]]:
    """The checker's own must-reject shapes and a suspension / pedal, one per refactored rule."""
    return [
        # an escape tone over a sustain, abandoned into a rest (exposed_second_over_sustain)
        [_n(62, Fraction(0), _Q, 0), _n(60, _Q, _E, 0), _n(72, _Q + _E + _E, _E, 0), _n(59, _Q, _Q, 1)],
        # the bar-16 leap-resolution a nearer voice steals (masked_resolution)
        [_n(62, Fraction(0), _Q, 0), _n(60, _Q, _E, 0), _n(72, _Q + _E, _Q, 0),
         _n(55, Fraction(0), _Q, 1), _n(59, _Q, _Q, 1)],
        # a seventh leapt into on beat 3 and leapt away (unprepared_dissonance)
        [_n(72, Fraction(0), _H, 0), _n(76, _H, _Q, 0), _n(72, _Q * 3, _Q, 0),
         _n(64, Fraction(0), _H, 1), _n(65, _H, _H, 1)],
        # a leap-isolated weak-beat minor second (exposed_second)
        [_n(72, Fraction(0), _H, 0), _n(76, _H, _Q, 0), _n(60, _Q * 3, _Q, 0),
         _n(64, Fraction(0), _H, 1), _n(67, _H, _Q, 1), _n(59, _Q * 3, _Q, 1)],
        # a suspension sustained into beat 3 resolving down, over a bar-long pedal in a third voice
        [_n(72, Fraction(0), _Q * 3, 0), _n(71, _Q * 3, _Q, 0), _n(64, Fraction(0), _H, 1),
         _n(62, _H, _Q, 1), _n(64, _Q * 3, _Q, 1), _n(48, Fraction(0), Fraction(1), 2)],
        # octaves on beats 1 and 2 through a passing sixteenth, which D013's attacks miss (beat_octaves)
        [_n(72, Fraction(0), _E + _E / 2, 0), _n(74, _E + _E / 2, _E / 2, 0), _n(76, _Q, _Q, 0),
         _n(60, Fraction(0), _Q, 1), _n(64, _Q, _Q, 1)],
        # G4/G3 -> F4/F3 an eighth apart, the upper voice a sixteenth early: octaves on consecutive
        # subdivisions that D013 walks through and W4 cannot sample (metric_parallels)
        [_n(67, Fraction(0), _E / 2, 0), _n(65, _E / 2, _E + _E / 2, 0),
         _n(55, Fraction(0), _E, 1), _n(53, _E, _E, 1)],
    ]


def _surfaces() -> list[tuple[list[Note], tuple[int, int]]]:
    """The woven Example A/B/C references (3-4 voices, three metres) and their time-prefix cuts -- a
    cut leaves unresolved tails, so the refactored rules fire -- plus the must-reject shapes."""
    out: list[tuple[list[Note], tuple[int, int]]] = []
    for woven, complex_of in ((example_a_woven, example_a), (example_b_woven, example_b),
                              (example_c_woven, example_c)):
        cx = complex_of()
        notes: list[Note] = to_notes(woven(), cx.key)
        out += [(notes[:cut], cx.metre) for cut in (len(notes), 2 * len(notes) // 3, len(notes) // 3)]
    return out + [(shape, _METRE) for shape in _shapes()]


def _linear_walk(vnotes: list[Note], positions: list[Fraction]) -> list[int | None]:
    return [_note_index_at(vnotes=vnotes, position=t) for t in positions]


def check_the_walk_names_the_note_the_linear_scan_names() -> None:
    for notes, _metre in _surfaces():
        instants: list[Fraction] = sorted(
            {t for n in notes for t in (n.onset, n.onset + n.duration, n.onset + n.duration / 2)})
        for vnotes in _split_by_voice(notes=notes).values():
            assert _sounding_index_walk(vnotes=vnotes, positions=instants) == _linear_walk(vnotes, instants)


def check_the_integer_walk_agrees_across_mixed_denominators() -> None:
    """MUST REJECT a comparison that is not exact: triplets against sixteenths, an int onset, a gap, and every
    position at an onset, at an end (a note ending exactly there is past), between, before the first and after the
    last. The walk compares raw tick ints, and the positions may still arrive as Fractions (the metre grid's,
    until `theory.metre` lands on Ticks): an off-by-one (< for <=) or a position landed off the grid names
    another note at one of these. A position the grid cannot carry (1/7) is REFUSED, never rounded."""
    third, sixth = Fraction(1, 3), Fraction(1, 6)
    vnotes = [_n(60, 0, third, 0), _n(62, third, sixth, 0), _n(64, _H, _E / 2, 0), _n(65, _H + _Q, sixth, 0),
              _n(67, Fraction(5, 4) - Fraction(1, 12), Fraction(1, 12), 0)]
    edges = {Fraction(t) for n in vnotes for t in (n.onset, n.onset + n.duration, n.onset + n.duration / 2)}
    instants = sorted(edges | {Fraction(-1, 5), Fraction(7, 12), Fraction(2)})
    assert _sounding_index_walk(vnotes=vnotes, positions=instants) == _linear_walk(vnotes, instants)
    with pytest.raises(AssertionError, match="off the 3840-tick grid"):
        _sounding_index_walk(vnotes=vnotes, positions=[Fraction(1, 7)])


def check_pair_vertical_indices_are_the_common_offsets_with_their_notes() -> None:
    for notes, _metre in _surfaces():
        by_voice = _split_by_voice(notes=notes)
        voices = sorted(by_voice)
        for i, va in enumerate(voices):
            for vb in voices[i + 1:]:
                a, b = by_voice[va], by_voice[vb]
                attacks = sorted({n.onset for n in a} | {n.onset for n in b})
                expected = [(t, _note_index_at(vnotes=a, position=t), _note_index_at(vnotes=b, position=t))
                            for t in attacks]
                assert _pair_vertical_indices(a_notes=a, b_notes=b) == [
                    e for e in expected if e[1] is not None and e[2] is not None]


def _faults_as_built_and_with(monkeypatch, walk) -> tuple[list, list]:
    built = [_check_piece(notes=notes, metre=metre) for notes, metre in _surfaces()]
    monkeypatch.setattr(timeline, "_sounding_index_walk", walk)
    swapped = [_check_piece(notes=notes, metre=metre) for notes, metre in _surfaces()]
    monkeypatch.undo()
    return built, swapped


def check_the_checker_reports_identical_faults_under_the_linear_scan(monkeypatch) -> None:
    built, linear = _faults_as_built_and_with(monkeypatch, _linear_walk)
    assert built == linear


def check_the_surfaces_raise_every_refactored_kind() -> None:
    kinds = {f.kind for notes, metre in _surfaces() for f in _check_piece(notes=notes, metre=metre)}
    assert _REFACTORED_KINDS <= kinds, sorted(_REFACTORED_KINDS - kinds)


def check_a_walk_naming_the_wrong_note_changes_the_faults(monkeypatch) -> None:
    def one_late(vnotes: list[Note], positions: list[Fraction]) -> list[int | None]:
        return [None if i is None or i + 1 >= len(vnotes) else i + 1 for i in _linear_walk(vnotes, positions)]
    built, wrong = _faults_as_built_and_with(monkeypatch, one_late)
    assert built != wrong


def check_the_beat_walk_skips_a_beat_where_one_voice_rests() -> None:
    """The upper voice is silent on beat 2 over a whole-bar C4: the beat walk yields beats 1, 3 and 4
    and nothing at beat 2 -- an open beat is neither an octave nor a not-octave, and W4's chain breaks
    on it."""
    upper: list[Note] = [_n(72, Fraction(0), _Q, 0), _n(74, _H, _Q, 0), _n(76, _Q * 3, _Q, 0)]
    lower: list[Note] = [_n(60, Fraction(0), Fraction(1), 1)]
    got = grid_verticals_for_pair(va=0, vb=1, a_notes=upper, b_notes=lower, metre=_METRE, step=_Q)
    assert [(v.t, v.na.pitch, v.nb.pitch) for v in got] == [
        (Fraction(0), 72, 60), (_H, 74, 60), (_Q * 3, 76, 60)]
