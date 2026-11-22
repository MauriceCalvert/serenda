"""Falsifiable focal requirements and independent automatic attestation."""
from dataclasses import replace
from fractions import Fraction

from analysis.grammar_audit.analysis_arpeggio_resolutions import arpeggio_resolutions
from analysis.grammar_audit.analysis_articulations import articulations
from analysis.grammar_audit.analysis_chord_rolls import chord_rolls
from analysis.grammar_audit.analysis_chord_strands import chord_strands
from analysis.grammar_audit.analysis_connectors import bridges
from analysis.grammar_audit.analysis_grips import grips
from analysis.grammar_audit.analysis_melodic_paths import melodic_paths
from analysis.grammar_audit.analysis_metre import bind_metre
from analysis.grammar_audit.analysis_open_fifths import open_fifths
from analysis.grammar_audit.analysis_ornament_shapes import ornaments
from analysis.grammar_audit.analysis_periodic_figures import periodic_figures
from analysis.grammar_audit.analysis_verticals import verticals
from analysis.grammar_audit.analysis_voice_doubling import voice_doublings
from analysis.grammar_audit.analysis_plan import AutomaticPlan, propose
from analysis.grammar_audit.analysis_shared_anchors import shared_anchors
from analysis.grammar_audit.analysis_transformed_reuse import transformed_reuse
from analysis.grammar_audit.analysis_variable_runs import variable_runs
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, MetreChange, Movement, Note, Score


def _note(part: int, onset: str | int, pitch: int, release: str | int) -> Note:
    return Note(Attack(part, Fraction(onset), pitch), Fraction(release), False, 1)


def _score(*notes: Note, changes: tuple[MetreChange, ...] = ()) -> Score:
    movement = Movement(1, "BWV", "fixture", 1, "fixture.mid", "fixture", 0, 384, 4, 4)
    ordered = tuple(sorted(notes, key=lambda item: (item.attack.at, item.attack.part, item.attack.pitch)))
    return Score(movement, ordered, changes)


def check_local_metre_is_a_context_change_without_a_new_attack() -> None:
    held = _note(2, "3/4", 48, "5/4")
    change = MetreChange(Fraction(1), 3, 8)
    score = _score(held, changes=(change,))
    metre = bind_metre(score)
    assert metre is not None
    initial = metre.at(Fraction(7, 8))
    assert initial is not None and initial.numerator == 4
    assert metre.at(Fraction(1)) == change
    assert score.notes == (held,)


def check_scalar_ascent_derives_the_change_of_attack_rate() -> None:
    line = tuple(note.attack for note in (_note(1, 0, 72, "1/8"), _note(1, "1/8", 74, "3/16"),
                                         _note(1, "3/16", 75, "1/4"), _note(1, "1/4", 77, "5/8")))
    assert variable_runs(line) == (SpanProof("variable scalar run", line),)
    assert not variable_runs(line[:-1] + (line[-1]._replace(at=Fraction(5, 16)),))
    assert not variable_runs(line[:-1] + (line[-1]._replace(pitch=79),))


def check_connector_requires_both_anchors_and_independent_support() -> None:
    left, middle, right = (_note(1, 0, 72, "1/16"), _note(1, "1/8", 74, "3/16"),
                           _note(1, "3/16", 67, "1/4"))
    bass = _note(2, "1/8", 55, "1/4")
    bindings = (PartFit(1, 3, (SpanProof("left", (left.attack,)), SpanProof("right", (right.attack,))),
                        (middle.attack,)),)
    assert bridges(_score(left, middle, right, bass), bindings) == (
        SpanProof("supported fifth connector", (middle.attack,), (left.attack, bass.attack, right.attack)),)
    assert not bridges(_score(left, middle, right), bindings)
    assert not bridges(_score(left, middle, right, bass._replace(release_doubt=True)), bindings)


def check_automatic_attestation_refuses_a_wrong_clock_and_a_missing_attack() -> None:
    notes = tuple(_note(1, index, pitch, index + 1) for index, pitch in enumerate((60, 62, 64, 65)))
    score = _score(*notes, changes=(MetreChange(Fraction(2), 3, 4),))
    candidate = propose(score, None, ())
    assert candidate.attest(score)
    assert not candidate.attest(replace(score, metre_changes=()))
    assert not candidate.attest(replace(score, notes=notes[:-1]))
    assert not AutomaticPlan(None, candidate.derivation).attest(score)


def check_later_metre_is_known_even_if_the_opening_is_missing() -> None:
    change = MetreChange(Fraction(2), 3, 8)
    score = _score(_note(1, 2, 60, 3), changes=(change,))
    score = replace(score, movement=score.movement._replace(numerator=None, denominator=None))
    metre = bind_metre(score)
    assert metre is not None and metre.changes == (change,)
    assert metre.at(Fraction(1)) is None
    assert metre.at(Fraction(2)) == change
    assert not propose(score, None, ()).attest(score)


def check_path_derives_a_turn_on_a_supported_rhythm() -> None:
    notes = (_note(1, 0, 60, "1/16"), _note(1, "1/16", 62, "1/8"),
             _note(1, "1/8", 64, "1/4"), _note(1, "1/4", 62, "3/8"))
    events = tuple(note.attack for note in notes)
    assert melodic_paths(events) == (SpanProof("conjunct path", events),)
    assert not melodic_paths(events[:-1] + (events[-1]._replace(pitch=71),))
    assert not melodic_paths(events[:-1] + (events[-1]._replace(at=Fraction(6, 25)),))


def check_grip_uses_a_chord_vocabulary() -> None:
    supported = _score(_note(1, 0, 60, 1), _note(1, 0, 64, 1), _note(1, 0, 67, 1))
    assert grips(supported) == (SpanProof("chord grip", tuple(note.attack for note in supported.notes)),)
    assert not grips(_score(_note(1, 0, 60, 1), _note(1, 0, 61, 1), _note(1, 0, 62, 1)))


def check_vertical_dependencies_keep_the_prior_note_identity() -> None:
    bass = _note(2, 0, 48, 1)
    upper = _note(1, "1/4", 64, "1/2")
    figures = verticals(_score(bass, upper))
    assert figures == (SpanProof("chord with shared support", (upper.attack,), (bass.attack,)),)
    short_gate = bass._replace(end=Fraction(1, 4))
    assert not verticals(_score(short_gate, upper))


def check_three_attack_ornament_must_return_to_its_anchor() -> None:
    triplet = (_note(1, 0, 72, "1/16").attack, _note(1, "1/16", 71, "1/8").attack,
               _note(1, "1/8", 72, "3/16").attack)
    assert ornaments(triplet) == (SpanProof("three-attack neighbour ornament", triplet),)
    assert not ornaments(triplet[:-1] + (triplet[-1]._replace(pitch=74),))


def check_open_fifth_needs_a_register_return_to_the_root() -> None:
    phrase = tuple(note.attack for note in (_note(2, 0, 43, "1/16"),
                                           _note(2, "1/16", 50, "3/16"),
                                           _note(2, "3/16", 55, "1/4")))
    assert open_fifths(phrase) == (SpanProof("open fifth figure", phrase),)
    assert not open_fifths(phrase[:-1] + (phrase[-1]._replace(pitch=56),))


def check_shared_anchor_leaves_the_first_attack_with_its_existing_operation() -> None:
    anchor = _note(2, 0, 62, "1/8").attack
    turn = _note(2, "1/8", 60, "1/4").attack
    back = _note(2, "1/4", 62, "3/8").attack
    figure = SpanProof("neighbour", (anchor, turn, back))
    bound = PartFit(2, 3, (SpanProof("arrival", (anchor,)),), (turn, back))
    assert shared_anchors((figure,), (bound,)) == (SpanProof("shared anchor: neighbour", (turn, back), (anchor,)),)
    assert not shared_anchors((figure,), ())


def check_shared_figure_emits_an_interior_island_between_already_bound_notes() -> None:
    events = tuple(Attack(1, Fraction(i, 8), pitch) for i, pitch in enumerate((60, 62, 65, 64, 62, 60)))
    figure = SpanProof("pattern", events)
    anchors = events[:2] + events[-2:]
    proof = (SpanProof("head", anchors[:2]), SpanProof("tail", anchors[2:]))
    bound = PartFit(1, 6, proof, events[2:4])
    assert SpanProof("shared anchor: pattern", events[2:4], anchors) in shared_anchors((figure,), (bound,))
    discontinuous = bound._replace(proof=(SpanProof("head", events[:3]), SpanProof("middle", (events[4],))))
    choices = shared_anchors((figure,), (discontinuous,))
    assert all(item.attacks != (events[3], events[5]) for item in choices)



def check_rolled_chord_requires_sounding_bass_and_regular_strokes() -> None:
    bass = _note(2, 0, 36, "1/4")
    upper = (_note(1, "1/96", 64, "1/48"), _note(1, "1/48", 67, "1/32"), _note(1, "1/32", 72, "1/4"))
    score = _score(bass, *upper)
    fitted = chord_rolls(score)
    assert fitted[0] == SpanProof("rolled chord", (bass.attack,), tuple(note.attack for note in upper))
    assert propose(score, None, ()).attest(score)
    assert not chord_rolls(_score(bass._replace(end=Fraction(1, 48)), *upper))
    assert not chord_rolls(_score(bass, *upper[:-1], upper[-1]._replace(attack=upper[-1].attack._replace(pitch=73))))


def check_recurrence_predicts_a_diatonic_image_of_an_earlier_figure() -> None:
    first = tuple(Attack(1, Fraction(i, 8), pitch) for i, pitch in enumerate((60, 62, 64, 65, 62, 60)))
    second = tuple(Attack(2, 1 + Fraction(i, 8), pitch) for i, pitch in enumerate((62, 64, 65, 67, 64, 62)))
    assert SpanProof("diatonic return", second, first) in transformed_reuse((first, second))
    assert not transformed_reuse((first, second[:-1] + (second[-1]._replace(at=Fraction(13, 8) + Fraction(1, 64)),)))


def check_doubling_includes_a_late_tone_inside_an_attested_gate() -> None:
    upper = _note(1, 0, 68, "1/4")
    lower = _note(2, "1/8", 56, "3/16")
    bound = (PartFit(2, 1, (SpanProof("known", (lower.attack,)),), ()),)
    assert voice_doublings(_score(upper, lower), bound) == (
        SpanProof("staggered doubling", (upper.attack,), (lower.attack,)),)
    assert not voice_doublings(_score(upper._replace(end=lower.attack.at), lower), bound)
    assert not voice_doublings(_score(upper._replace(release_doubt=True), lower), bound)


def check_spread_chord_depends_on_the_bass_and_later_fifth() -> None:
    bass = _note(3, 0, 39, "1/8")
    third = _note(2, 0, 67, "1/4")
    fifth = _note(1, "1/16", 70, "1/4")
    bound = tuple(PartFit(note.attack.part, 1, (SpanProof("known", (note.attack,)),), ()) for note in (bass, fifth))
    assert chord_strands(_score(bass, third, fifth), bound) == (
        SpanProof("overlapping chord strands", (third.attack,), (bass.attack, fifth.attack)),)
    assert not chord_strands(_score(bass, third, fifth), bound[:1])
    assert not chord_strands(_score(bass._replace(end=fifth.attack.at), third, fifth), bound)


def check_short_periodic_cell_requires_three_attested_bar_phases() -> None:
    clock = bind_metre(_score())
    assert clock is not None
    offsets = (Fraction(0), Fraction(1, 8), Fraction(3, 16), Fraction(1, 4))
    line = tuple(Attack(1, bar + at, pitch + bar * 2)
                 for bar in range(3) for at, pitch in zip(offsets, (60, 64, 62, 67)))
    found = periodic_figures((line,), clock)
    assert found[-1] == SpanProof("periodic figure return", line[8:], line[:4])
    assert not periodic_figures((line[:-4],), clock)
    altered = line[:8] + tuple(event._replace(at=event.at + Fraction(1, 16)) for event in line[8:])
    assert not periodic_figures((altered,), clock)


def check_attestation_reconciles_repeated_midi_records_at_one_coordinate() -> None:
    root = _note(1, 0, 60, 1)
    score = _score(root, root, _note(1, 0, 64, 1), _note(1, 0, 67, 1))
    result = propose(score, None, ())
    assert result.attest(score)
    assert not result.attest(replace(score, notes=score.notes[1:]))


def check_rearticulation_requires_an_actually_separate_attack() -> None:
    first, second = _note(1, 0, 36, 1), _note(1, 1, 36, 2)
    known = (PartFit(1, 1, (SpanProof("bound", (first.attack,)),), (second.attack,)),)
    clock = bind_metre(_score(first, second))
    assert articulations(_score(first, second), known, clock) == (
        SpanProof("rearticulated pitch", (second.attack,), (first.attack,)),)
    assert not articulations(_score(first._replace(end=Fraction(5, 4)), second), known, clock)
    assert not articulations(_score(first._replace(release_doubt=True), second), known, clock)


def check_handoff_needs_the_exact_boundaries_of_both_gates() -> None:
    first = _note(1, 0, 62, "1/8")
    shared = _note(2, "1/8", 62, "3/8")
    last = _note(1, "3/8", 62, "1/2")
    known = (PartFit(1, 2, (SpanProof("bound", (first.attack, last.attack)),), ()),)
    assert articulations(_score(first, shared, last), known, None) == (
        SpanProof("pitch handed between actuators", (shared.attack,), (first.attack, last.attack)),)
    assert not articulations(_score(first, shared._replace(end=Fraction(1, 4)), last), known, None)


def check_broken_chord_has_to_move_by_semitone_into_the_arrival() -> None:
    line = tuple(Attack(1, Fraction(i, 8), pitch) for i, pitch in enumerate((55, 51, 47, 48)))
    assert arpeggio_resolutions(line) == (SpanProof("arpeggiated leading-tone resolution", line),)
    assert not arpeggio_resolutions(line[:-1] + (line[-1]._replace(pitch=49),))
    assert not arpeggio_resolutions(line[:1] + (line[1]._replace(pitch=53),) + line[2:])
