"""The PART kinds, `part_fusion` and `part_collision` (docs/Tier3_Design/nvoice_parts.md S5.3-S5.4; the parts core's K9d).

Falsifiers first (E007): every must-reject fixture yields its kind through `check_piece` on a formation's scope, at
WARNING severity, and every must-pass fixture that an exemption passes has a twin without the exemption that fires,
so the exemption is shown doing the work. The scopes are the shipped formations' (`formation_scope(load_formation
(...))`), every voice given a range, since a formation's scope has none (tests/pair_scope_test.py).
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from checker.pair_scope import PAIR_DEFAULT, episode_scope, formation_scope
from checker.part_collision_attacks import joint_attacks
from checker.part_fusion_ruler import FUSION_DOUBLED, FUSION_FUSED, fusion_hits, fusion_rows
from checker.part_slices import slice_table
from checker import piece_checker
from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_parts import part_faults
from common.constants_piece import PIECE_CADENCE_SPAN_PREFIX
from common.domain import Note
from common.formation_load import load_formation
from common.pair_relations_load import exact, load_pair_relations

_METRE: tuple[int, int] = (4, 4)
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)
_KINDS: frozenset[str] = frozenset({"part_fusion", "part_collision"})
# A scale up and down, four bars of quarters: every step moves.
_SCALE: list[int] = [64, 65, 67, 69, 71, 72, 74, 72, 71, 69, 67, 65, 64, 65, 67, 69]


def _notes(voice: int, pitches: list[int], start: Fraction = Fraction(0), dur: Fraction = _Q) -> list[Note]:
    return [Note(pitch=p, onset=start + i * dur, duration=dur, voice=voice, degree=1) for i, p in enumerate(pitches)]


def _timed(voice: int, events: list[tuple[Fraction, Fraction, int]]) -> list[Note]:
    return [Note(pitch=p, onset=t, duration=d, voice=voice, degree=1) for t, d, p in events]


def _parts(notes: list[Note], formation: str, spans: list[PieceSpan] | None = None) -> list[PieceFault]:
    """The part-kind faults `check_piece` reports on *notes* under the shipped formation's scope."""
    ranges = {v: (29, 100) for v in {n.voice for n in notes}}
    faults = piece_checker.check_piece(notes=notes, metre=_METRE, spans=spans, voice_ranges=ranges,
                         pairs=formation_scope(load_formation(formation)), check_span_boundary=False)
    return [f for f in faults if f.kind in _KINDS]


def _lockstep_thirds(upper: int = 0, lower: int = 1) -> list[Note]:
    """Four bars of the scale in parallel major thirds, one rhythm."""
    return _notes(upper, _SCALE) + _notes(lower, [p - 4 for p in _SCALE])


# --- must-reject ------------------------------------------------------------------------------------------------------


def check_lockstep_thirds_between_two_players_are_a_sustained_fusion() -> None:
    [fault] = _parts(_lockstep_thirds(), "duo_2")
    assert (fault.kind, fault.voices, fault.onset, fault.severity) == ("part_fusion", (0, 1), Fraction(0), "warning")
    assert fault.detail.startswith("the soprano and the bass are fused for 4 bars running (bars 1-4)")


def check_two_players_parked_on_one_repeated_note_collide() -> None:
    notes = _notes(0, [74] * 4) + _notes(1, [74] * 4)
    [fault] = _parts(notes, "duo_2")
    assert (fault.kind, fault.voices, fault.severity) == ("part_collision", (0, 1), "warning")
    assert "4 unison attacks running" in fault.detail and "a unison held 4 beats" in fault.detail


def check_a_unison_held_two_beats_collides() -> None:
    notes = (_timed(0, [(Fraction(0), _Q, 72), (_Q, _H, 74), (3 * _Q, _Q, 76)])
             + _timed(1, [(Fraction(0), _Q, 69), (_Q, _H, 74), (3 * _Q, _Q, 71)]))
    [fault] = _parts(notes, "duo_2")
    assert (fault.kind, fault.onset, fault.severity) == ("part_collision", _Q, "warning")
    assert "a unison held 2 beats, past the formation's 1" in fault.detail and "running" not in fault.detail


def check_a_double_stops_upper_member_is_the_line_the_collision_reads() -> None:
    """The lower part's equal-duration double-stops put their TOP in unison with the upper part twice running: the part
    kinds read the top (the census's reading), where `by_voice` keeps each chord's head and would see no unison."""
    notes = (_notes(0, [74, 76, 72, 71])
             + _timed(1, [(Fraction(0), _Q, 55), (Fraction(0), _Q, 74), (_Q, _Q, 57), (_Q, _Q, 76),
                          (_H, _Q, 48), (3 * _Q, _Q, 50)]))
    [fault] = _parts(notes, "duo_2")
    assert (fault.kind, fault.voices, fault.severity) == ("part_collision", (0, 1), "warning")
    assert "2 unison attacks running" in fault.detail


# --- must-pass --------------------------------------------------------------------------------------------------------


def check_a_crossing_in_contrary_motion_is_neither() -> None:
    notes = _notes(0, [67, 65, 64, 60, 62, 64, 65, 67]) + _notes(1, [60, 62, 65, 67, 65, 63, 62, 60])
    assert _parts(notes, "duo_2") == []


def check_a_single_passing_unison_attack_is_neither() -> None:
    notes = _notes(0, [72, 74, 76, 77]) + _notes(1, [67, 74, 71, 69])
    assert _parts(notes, "duo_2") == []


def _arrival(bass_before: int) -> list[Note]:
    """Two trebles on D5 on bar 1's last beat and again on bar 2's downbeat, the bass moving *bass_before* -> C3 there."""
    trebles = [_timed(v, [(Fraction(0), 3 * _Q, p), (3 * _Q, _Q, 74), (Fraction(1), _Q, 74), (5 * _Q, 3 * _Q, q)])
               for v, p, q in ((0, 79, 76), (1, 67, 71))]
    bass = _timed(2, [(Fraction(0), 3 * _Q, 36), (3 * _Q, _Q, bass_before), (Fraction(1), Fraction(1), 48)])
    return trebles[0] + trebles[1] + bass


def check_a_unison_run_onto_a_five_one_downbeat_is_exempt() -> None:
    """G2 -> C3 into the bar line: the downbeat attack is exempt (rule 2), so the run counts one attack and the unison
    held before the arrival is exactly one beat."""
    assert _parts(_arrival(bass_before=43), "trio_3") == []


def check_the_same_run_with_the_bass_arriving_by_step_collides() -> None:
    """The twin that shows rule 2 doing the work: B2 -> C3 is not 5 -> 1."""
    [fault] = _parts(_arrival(bass_before=47), "trio_3")
    assert (fault.kind, fault.voices, fault.onset) == ("part_collision", (0, 1), 3 * _Q)


def check_the_same_run_inside_a_cadence_span_is_exempt() -> None:
    """Rule 1: the step-arrival twin that collides above passes inside a span the plan marks as a cadence."""
    cadence = PieceSpan(name=f"{PIECE_CADENCE_SPAN_PREFIX}_final", start=Fraction(0), end=Fraction(2))
    assert _parts(_arrival(bass_before=47), "trio_3", spans=[cadence]) == []


def check_a_crossing_exempt_span_exempts_nothing() -> None:
    entry = PieceSpan(name="entry@1", start=Fraction(0), end=Fraction(2), crossing_exempt=True)
    assert [f.kind for f in _parts(_arrival(bass_before=47), "trio_3", spans=[entry])] == ["part_collision"]


def check_an_octave_doubled_line_is_doubled_not_fused() -> None:
    """Four bars of one line an octave apart: every fusion condition holds, so without the doubled-bar exemption it
    would be a sustained fusion -- shown on the ruler with the exemption withheld."""
    notes = _notes(0, _SCALE) + _notes(1, [p - 12 for p in _SCALE])
    assert _parts(notes, "duo_2") == []
    table = slice_table(notes=notes, bar_lines=tuple(Fraction(i) for i in range(5)))
    relations = load_pair_relations()
    assert set(fusion_rows(table, 0, 1, relations)) == {FUSION_DOUBLED}
    withheld = replace(relations, doubling_pc_share=1.5)
    assert set(fusion_rows(table, 0, 1, withheld)) == {FUSION_FUSED}
    assert len(fusion_hits(table, [(0, 1)], withheld, fusion_max_bars=1)) == 1


def check_lockstep_thirds_on_one_keyboard_are_not_a_part_pair() -> None:
    """obbligato_1's rh and lh share a body: never visited. The solo holds whole notes far above."""
    notes = _lockstep_thirds(upper=1, lower=2) + _notes(0, [96, 95, 96, 95], dur=Fraction(1))
    assert _parts(notes, "obbligato_1") == []


def check_the_default_scope_visits_no_part_pair() -> None:
    ranges = {0: (29, 100), 1: (29, 100)}
    for notes in (_lockstep_thirds(), _notes(0, [74] * 4) + _notes(1, [74] * 4)):
        faults = piece_checker.check_piece(notes=notes, metre=_METRE, voice_ranges=ranges, pairs=PAIR_DEFAULT)
        assert not [f for f in faults if f.kind in _KINDS]


def check_a_32nd_hand_off_is_not_a_unison_run() -> None:
    """A attacks p at t while B attacked p a 32nd earlier and attacks q != p at t, twice running: the joint attacks
    pair ONE-TO-ONE, exact coincidences first, so no unison joint attack exists (the census's earliest-partner match
    would pair each of A's attacks with B's 32nd and read a false run -- BWV 1039/2 bars 17, 42, 107)."""
    t32 = Fraction(1, 32)
    notes = (_notes(0, [72, 74, 76, 77])
             + _timed(1, [(Fraction(0), _Q - t32, 67), (_Q - t32, t32, 74), (_Q, _Q - t32, 71), (_H - t32, t32, 76),
                          (_H, _Q, 72), (3 * _Q, _Q, 69)]))
    assert _parts(notes, "duo_2") == []
    table = slice_table(notes=notes, bar_lines=(Fraction(0), Fraction(1)))
    joints = joint_attacks(table.line(0), table.line(1), exact(load_pair_relations().coincidence_tolerance))
    assert [(j.time, j.unison) for j in joints] == [(Fraction(0), False), (_Q, False), (_H, False), (3 * _Q, False)]


def check_a_double_stop_a_step_from_the_upper_part_is_no_collision() -> None:
    """Its HEAD in unison once and its top a step away: the top is read, so there is no unison attack at all."""
    notes = (_notes(0, [67, 69, 71, 72])
             + _timed(1, [(Fraction(0), _Q, 67), (Fraction(0), _Q, 69), (_Q, _Q, 60), (_Q, _Q, 64),
                          (_H, _Q, 59), (_H, _Q, 62), (3 * _Q, _Q, 60)]))
    assert _parts(notes, "duo_2") == []


# --- the time base, the scope and the bounds --------------------------------------------------------------------------


def check_a_third_voices_attack_cuts_the_slices_and_the_top_is_read() -> None:
    notes = _notes(0, [72], dur=Fraction(1)) + _timed(1, [(Fraction(0), Fraction(1), 60), (Fraction(0), Fraction(1), 64)])
    notes += _notes(2, [48, 50, 52, 53])
    table = slice_table(notes=notes, bar_lines=(Fraction(0), Fraction(1)))
    assert table.starts == (Fraction(0), _Q, _H, 3 * _Q)
    assert [table.top(k, 1) for k in range(4)] == [64] * 4


def check_a_note_sounds_to_its_end_or_its_voices_next_attack() -> None:
    """72 is cut by the voice's own next attack at 1/2; 74 ends at 3/4, so the slice another voice cuts there is silent."""
    notes = _timed(0, [(Fraction(0), Fraction(1), 72), (_H, _Q, 74)]) + _timed(1, [(Fraction(0), 3 * _Q, 60),
                                                                                   (3 * _Q, _Q, 62)])
    table = slice_table(notes=notes, bar_lines=(Fraction(0), Fraction(1)))
    assert table.line(0).struck[0] == ((72, _H),)
    assert [table.top(k, 0) for k in range(len(table.starts))] == [72, 74, None]


def check_distinct_pairs_are_the_pairs_of_different_bodies() -> None:
    assert formation_scope(load_formation("trio_3")).distinct_pairs([0, 1, 2]) == [(0, 1), (0, 2), (1, 2)]
    assert formation_scope(load_formation("obbligato_1")).distinct_pairs([0, 1, 2]) == [(0, 1), (0, 2)]
    assert formation_scope(load_formation("keyboard_2")).distinct_pairs([0, 1]) == []
    assert PAIR_DEFAULT.distinct_pairs([0, 1, 2]) == []


def check_a_formation_scope_carries_the_formations_bounds_and_no_other_does() -> None:
    formation = load_formation("duo_2")
    scope = formation_scope(formation)
    assert (scope.fusion_max_bars, scope.collision_max_beats) == (formation.fusion_max_bars, formation.collision_max_beats)
    assert (PAIR_DEFAULT.fusion_max_bars, PAIR_DEFAULT.collision_max_beats) == (None, None)
    assert (episode_scope(formation).fusion_max_bars, episode_scope(formation).collision_max_beats) == (None, None)


def check_a_distinct_pair_with_no_bounds_is_refused_naming_formation_scope() -> None:
    """MUST REJECT: the episode gates' scope has duo_2's distinct pair but no veto bounds, so the part kinds
    refuse it, naming the scope that carries them."""
    with pytest.raises(AssertionError, match="formation_scope"):
        part_faults(notes=_lockstep_thirds(), metre=_METRE, pairs=episode_scope(load_formation("duo_2")), spans=None)
