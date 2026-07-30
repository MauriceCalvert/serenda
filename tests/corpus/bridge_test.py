"""Guards for the pattern->gesture bridge (gesture_design.md sec.6).

Each checker ships with an input it must reject (falsifiable): wrong direction
inference, wrong interval typing, wrong rhythm rendering would all fail here.
"""
from corpus.pipeline.bridge import archetype, interval_types, rhythm_strings


def check_ascending_steps_are_scalar() -> None:
    types, direction = interval_types((10, 10, 10))
    assert types == ["step", "step", "step"], types
    assert direction == "ascending", direction
    assert archetype((10, 10, 10), types) == "scalar"


def check_descending_steps_typed_as_step_not_back() -> None:
    # net descent -> direction is descending; each -1 degree is a step IN that direction
    types, direction = interval_types((-10, -10, -10))
    assert direction == "descending", direction
    assert types == ["step", "step", "step"], types


def check_gap_fill_leap_then_back() -> None:
    # ascending triad leap (+3 degrees) then two contrary steps (gap fill)
    types, direction = interval_types((30, -10, -10))
    assert direction == "ascending", direction
    assert types == ["leap", "back", "back"], types
    assert archetype((30, -10, -10), types) == "triadic"


def check_skip_is_third() -> None:
    types, _ = interval_types((20, 20))
    assert types == ["skip", "skip"], types


def check_hold_is_zero_interval() -> None:
    types, _ = interval_types((0, 10, 10))
    assert types[0] == "hold", types


def check_all_holds_are_rhythmic_not_scalar() -> None:
    types, _ = interval_types((0, 0))
    assert types == ["hold", "hold"], types
    assert archetype((0, 0), types) == "rhythmic"


def check_chromatic_interval_marks_archetype() -> None:
    # an interval not a multiple of 10 == an accidental moved
    types, _ = interval_types((-5, -5, -5))
    assert archetype((-5, -5, -5), types) == "chromatic"


def check_rhythm_strings_whole_note_fractions() -> None:
    assert rhythm_strings((0.125, 0.125, 0.25)) == ["1/8", "1/8", "1/4"]
    assert rhythm_strings((0.375, 0.125)) == ["3/8", "1/8"]


def check_rhythm_rejects_nonpositive_duration() -> None:
    raised = False
    try:
        rhythm_strings((0.125, 0.0))
    except AssertionError:
        raised = True
    assert raised, "zero duration must assert"
