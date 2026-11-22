"""The witness verifier must distinguish music relations from nearby lookalikes."""
from fractions import Fraction

import pytest

from analysis.grammar_audit.audit_time_scaling import scaled_excerpt
from analysis.grammar_audit.audit_types import Attack, Claim, Movement, Note, Score
from analysis.grammar_audit.audit_witness import verify


def _score(*parts: tuple[int, int, tuple[int, ...]]) -> Score:
    notes = tuple(Note(Attack(part, Fraction(start + i, 16), pitch),
                       Fraction(start + i + 1, 16), False, 1)
                  for part, start, pitches in parts for i, pitch in enumerate(pitches))
    movement = Movement(1, "BWV", "fixture", 1, "fixture.mid", "fixture", 0, 480, 4, 4)
    return Score(movement, tuple(sorted(notes, key=lambda note: (note.attack.at, note.attack.part))), ())


def _claim(operation: str, source: list, target: list, **values: object) -> Claim:
    return Claim("fixture", operation, {"source": source, "target": target, **values})


def check_transposed_copy_rejects_copy_past_its_actual_extent() -> None:
    score = _score((1, 0, (65, 64, 65, 70)), (2, 16, (48, 47, 48, 48)))
    short = _claim("transpose", [1, 0, "3/16"], [2, 1, "19/16"], shift=-17)
    wrong = _claim("transpose", [1, 0, "1/4"], [2, 1, "5/4"], shift=-17)
    assert verify(score, short).matched
    assert "MIDI 53" in verify(score, wrong).detail
    assert not verify(score, wrong).matched


def check_anchor_and_moving_line_are_independent() -> None:
    score = _score((1, 0, (74, 69)), (2, 0, (69, 69)), (1, 16, (62, 57)), (2, 16, (69, 69)))
    moving = _claim("transpose", [1, 0, "1/8"], [1, 1, "9/8"], shift=-12)
    anchor = _claim("transpose", [2, 0, "1/8"], [2, 1, "9/8"], shift=0)
    wrong = _claim("transpose", [2, 0, "1/8"], [2, 1, "9/8"], shift=-12)
    assert verify(score, moving).matched
    assert verify(score, anchor).matched
    assert not verify(score, wrong).matched


def check_diatonic_inversion_refuses_chromatic_reflection() -> None:
    pitches = (60, 62, 64, 65, 62, 64, 60)
    correct = (77, 76, 74, 72, 76, 74, 77)
    chromatic = tuple(77 - (pitch - pitches[0]) for pitch in pitches)
    scale = [0, 2, 4, 5, 7, 9, 11]
    claim = _claim("scale_inversion", [1, 0, "7/16"], [1, 1, "23/16"],
                   source_scale=scale, target_scale=scale, anchor=77)
    assert verify(_score((1, 0, pitches), (1, 16, correct)), claim).matched
    assert not verify(_score((1, 0, pitches), (1, 16, chromatic)), claim).matched


def check_tonal_answer_changes_one_dominant_role() -> None:
    score = _score((1, 0, (72, 71, 72, 67, 68, 67)), (2, 16, (79, 78, 79, 72, 75, 74)))
    good = _claim("tonal_answer", [1, 0, "3/8"], [2, 1, "11/8"],
                  tonic=0, dominant=7, structural_dominants=[3])
    wrong = _claim("tonal_answer", [1, 0, "3/8"], [2, 1, "11/8"],
                   tonic=0, dominant=7, structural_dominants=[3, 5])
    assert verify(score, good).matched
    assert not verify(score, wrong).matched


def check_segmented_copy_covers_entire_source() -> None:
    score = _score((1, 0, (77, 68, 62, 67)), (2, 16, (41, 44, 43, 48)))
    good = _claim("segmented_transpose", [1, 0, "1/4"], [2, 1, "5/4"],
                  segments=[[1, -36], [1, -24], [2, -19]])
    partial = _claim("segmented_transpose", [1, 0, "1/4"], [2, 1, "5/4"],
                     segments=[[1, -36], [1, -24]])
    assert verify(score, good).matched
    with pytest.raises(AssertionError, match="partition"):
        verify(score, partial)


def check_hold_uses_exclusive_release_and_requires_trusted_gate() -> None:
    score = _score((1, 0, (67,)), (2, 1, (43,)))
    claim = Claim("arrival", "sounding_together", {"held": [1, 0, 67], "entry": [2, "1/16", 43]})
    assert not verify(score, claim).matched
    held, entry = score.notes
    continued = Score(score.movement, (held._replace(end=Fraction(1, 8)), entry), ())
    doubtful = Score(score.movement, (held._replace(end=Fraction(1, 8), release_doubt=True), entry), ())
    assert verify(continued, claim).matched
    assert not verify(doubtful, claim).matched


def check_scaled_shape_needs_pitch_and_rhythm_match() -> None:
    pitches = (60, 62, 64, 65, 67, 69, 65, 64)
    original = _score((1, 0, pitches)).notes
    copy = tuple(Note(Attack(2, Fraction(1) + note.attack.at * 2, note.attack.pitch + 7),
                      Fraction(1) + note.end * 2, False, 2) for note in original)
    found = scaled_excerpt(original + copy)
    assert found is not None and found[2] == 2
    mutated = copy[-1]._replace(attack=copy[-1].attack._replace(pitch=61))
    assert scaled_excerpt(original + copy[:-1] + (mutated,)) is None


def check_rolled_sonority_uses_pitch_classes_and_gate() -> None:
    score = _score((1, 4, (64, 67, 72)), (2, 1, (48,)))
    bass, *pitches = score.notes
    held = bass._replace(end=Fraction(1))
    corpus = Score(score.movement, (held, *pitches), ())
    good = Claim("roll", "sonority", {"window": ["1/4", "7/16"], "pitch_classes": [0, 4, 7]})
    wrong = Claim("roll", "sonority", {"window": ["1/4", "7/16"], "pitch_classes": [0, 3, 7]})
    assert verify(corpus, good).matched
    assert not verify(corpus, wrong).matched
    uncertain = Score(score.movement, (held._replace(release_doubt=True), *pitches[:-1]), ())
    assert not verify(uncertain, good).matched


def check_terminal_delay_is_applied_only_to_last_attack() -> None:
    base = _score((1, 0, (60, 62, 60)), (2, 16, (64, 66)))
    end = Note(Attack(2, Fraction(19, 16), 76), Fraction(5, 4), False, 2)
    score = Score(base.movement, (*base.notes, end), ())
    good = _claim("segmented_transpose", [1, 0, "3/16"], [2, 1, "5/4"],
                  segments=[[2, 4], [1, 16]], terminal_delay="1/16")
    wrong = _claim("segmented_transpose", [1, 0, "3/16"], [2, 1, "19/16"],
                   segments=[[2, 4], [1, 16]])
    assert verify(score, good).matched
    assert not verify(score, wrong).matched
