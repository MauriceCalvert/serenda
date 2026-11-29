# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Stage E: the pure minor leading-tone spelling rule (theory.leading_tone) and its agreement
with the counterpoint solver's law_leading_tone -- the two implementations that must not drift.

The rule is the reference the demo renderer spells by and the conformance oracle checks the
solver against; this pins the rule's own behaviour by hand and proves the solver's EMITTED
pairs are spelled exactly as the rule spells them (so the demo sounds what was certified)."""

import pytest
from fractions import Fraction

from theory.leading_tone import leading_tone_alterations


def check_ascending_leading_tone_is_raised() -> None:
    # 5-6-7-8: melodic-minor ascent raises both 6 and 7.
    assert leading_tone_alterations([5, 6, 7, 1], [0, 1, 2, 3], "Am") == [0, 1, 1, 0]


def check_descending_line_is_natural() -> None:
    # 1-7-6-5: a falling leading tone (and submediant) is natural.
    assert leading_tone_alterations([1, 7, 6, 5], [0, -1, -2, -3], "Am") == [0, 0, 0, 0]


def check_lower_neighbour_to_tonic_is_raised() -> None:
    # 1-7-1: the 7 rises back to the tonic, so it is the raised leading tone.
    assert leading_tone_alterations([1, 7, 1], [0, -1, 0], "Am") == [0, 1, 0]


def check_seventh_leaping_away_is_raised() -> None:
    # A 7 not left by a descending step is raised (a leap away is not a descending step).
    assert leading_tone_alterations([7, 3], [0, -4], "Am") == [1, 0]


def check_last_note_seventh_is_raised() -> None:
    assert leading_tone_alterations([1, 7], [0, -1], "Am") == [0, 1]


def check_submediant_not_into_raised_seventh_is_natural() -> None:
    # 6-7-6: the 7 falls back, so it is natural, so the 6 before it is not raised either.
    assert leading_tone_alterations([6, 7, 6], [0, 1, 0], "Am") == [0, 0, 0]


def check_major_key_carries_no_alteration() -> None:
    assert leading_tone_alterations([5, 6, 7, 1], [0, 1, 2, 3], "C") == [0, 0, 0, 0]


def check_length_mismatch_is_rejected() -> None:
    raised = False
    try:
        leading_tone_alterations([7], [0, 1], "Am")
    except AssertionError:
        raised = True
    assert raised, "a degrees/pitch_levels length mismatch must be rejected"


def check_rule_matches_the_solver_emitted_spelling() -> None:
    """Every pair the minor solver EMITS is spelled exactly as the pure rule spells its degree
    contour -- the guarantee the demo (which spells via the rule) sounds the certified pitches."""
    from counterpoint.frame import MODE_PLAIN
    from counterpoint.solve import enumerate_pairs
    from tests.counterpoint.support import dominant_slot, make_frame, tonic_slot

    slots = (
        tonic_slot("Am", 9, Fraction(0), Fraction(1)),
        dominant_slot("Am", 4, frozenset({7}), Fraction(1), Fraction(2)),
    )
    frame = make_frame(key="Am", slots=slots, n_bars=2, invertibility=MODE_PLAIN)
    pairs = enumerate_pairs(frame=frame, limit=400)
    assert pairs, "the minor sample is vacuous"
    for pair in pairs:
        for line in pair.voices:
            expected = leading_tone_alterations(line.degrees, line.pitch_levels, "Am")
            assert line.alterations == expected, (
                f"solver spelled {line.alterations} but the rule spells {expected} for "
                f"degrees={line.degrees} pitch_levels={line.pitch_levels}"
            )


def check_minor_always_takes_the_melodic_raise_and_owes_the_leading_note_duty() -> None:
    """MUST-REJECT a natural-minor read: 560cc45b2 (2026-11-28) removed the `natural_minor` option and the same-day
    ruling that introduced it was withdrawn (subject_search_meterless.md): a minor line ALWAYS takes the melodic
    raises, so the ascent below is raised and the leading note abandoned by a leap breaks LN-b."""
    from theory.leading_tone_duty import duty_broken
    assert leading_tone_alterations([5, 6, 7, 1], [0, 1, 2, 3], "Am") == [0, 1, 1, 0]
    assert leading_tone_alterations([7, 3], [0, -4], "Am") == [1, 0]
    with pytest.raises(TypeError):
        leading_tone_alterations([7, 3], [0, -4], "Am", natural_minor=True)
    broken = dict(levels=[0, 1, -3], degrees=[6, 7, 3], key="Am", bound_from=0, closed=True)
    assert duty_broken(**broken), "the melodic rule's leading note abandoned by a leap breaks LN-b"
