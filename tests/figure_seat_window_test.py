"""The figure reserve reads the resolved chord root and actual sounding edges."""

from common.testing.dto_builders import a_instrument, a_slot
from register.seat_window import fig_seat_window
from register.skeleton import octave_seats, root_degree_in_frame


def check_a_downward_figure_uses_the_frame_steps_at_the_physical_floor() -> None:
    slot = a_slot(numeral="vi", root_pc=9, chord_pcs=frozenset({0, 4, 9}))
    oboe = a_instrument(sounding_low=60, sounding_high=84)
    degree = root_degree_in_frame(slot=slot, frame_key="C")
    reserve = fig_seat_window(fig_inst=oboe, up=0, down=3, root_frame=(slot, "C"))
    assert reserve == (2, 65, 84)
    assert 69 in {midi for _, midi in octave_seats(degree, "C", *reserve)}

    raised_floor = a_instrument(sounding_low=65, sounding_high=84)
    too_low = fig_seat_window(fig_inst=raised_floor, up=0, down=3, root_frame=(slot, "C"))
    assert 69 not in {midi for _, midi in octave_seats(degree, "C", *too_low)}


def check_the_top_key_stays_available_unless_the_chord_raises_it() -> None:
    recorder = a_instrument(sounding_low=53, sounding_high=76)
    natural = a_slot()
    raised = a_slot(chord_pcs=frozenset({0, 5, 7}), raised_natural_pcs=frozenset({4}))
    natural_budget = fig_seat_window(fig_inst=recorder, up=0, down=3, root_frame=(natural, "C"))
    raised_budget = fig_seat_window(fig_inst=recorder, up=0, down=3, root_frame=(raised, "C"))
    assert {midi for _, midi in octave_seats(1, "C", *natural_budget)} == {60, 72}
    assert {midi for _, midi in octave_seats(1, "C", *raised_budget)} == {60}
