"""The imitative span's own seat geometry (#0466 / register_authority.md S4).

An entry span's candidates and window come from the LINE, not from the figure-cell budget. The
must-reject fixtures are the three the figure budget got wrong: a line whose BOTTOM leaves the
compass (the budget only checks a top), a line that fits nowhere (must be refused by name, not
clamped), and an inverted lead (whose sounding line is the mirror, not the subject).
"""
from common.testing.dto_builders import a_pair, a_scoring
from planner.entry_line_seats import line_home_seat, line_seats, voice_compass
from planner.entry_material_line import entry_line
from planner.entry_planner_octaves import line_pitches


def check_line_seats_are_the_octaves_the_whole_line_fits() -> None:
    """Every returned seat sounds its whole line inside the compass -- both ends, not just the
    top -- and every octave that does is returned."""
    degrees, levels = [1, 2, 3, 1], [0, 1, 2, 0]
    seats = line_seats(degrees=degrees, pitch_levels=levels, key="C", compass=(53, 89))
    assert seats, "a four-note stepwise line must seat somewhere on a 53-89 hand"
    for root, low, high in seats:
        assert 53 <= low and high <= 89, f"seat {root} sounds [{low},{high}], outside 53-89"
    # exhaustive: no octave outside the returned set fits
    returned = {root for root, _lo, _hi in seats}
    for octave in range(1, 8):
        pitches = line_pitches(first_degree=1, pitch_levels=levels, key="C",
                               first_octave=octave)
        fits = 53 <= min(pitches) and max(pitches) <= 89
        assert fits == (12 * (octave + 1) in returned), (
            f"octave {octave} fits={fits} but returned={12 * (octave + 1) in returned}")


def check_a_line_whose_bottom_leaves_the_compass_is_rejected() -> None:
    """MUST REJECT: the figure-cell budget checks only the cell's TOP against the ceiling and
    reserves a FIXED floor; a line's own bottom is what leaves the hand. A line spanning two
    octaves has no seat on a one-octave compass, and that is refused by name (L030), never
    clamped to a seat it does not fit."""
    seats = line_seats(degrees=[1, 1, 1], pitch_levels=[0, -7, 7], key="C", compass=(60, 72))
    assert seats == (), f"a line spanning more than the compass must seat nowhere, got {seats}"
    # and the same line DOES seat once the compass holds it
    assert line_seats(degrees=[1, 1, 1], pitch_levels=[0, -7, 7], key="C", compass=(48, 84)), (
        "the fixture must be rejected for its WIDTH, not because the line is malformed")


def check_line_home_seat_takes_out_the_lines_own_centre_offset() -> None:
    """The frame's home is a sounding CENTRE and a seat is a chord ROOT, so the conversion is the
    line's own offset. A line sitting entirely ABOVE its root seats its root BELOW the home."""
    seats = line_seats(degrees=[1, 2, 3, 1], pitch_levels=[0, 1, 2, 0], key="C",
                       compass=(53, 89))
    root, low, high = seats[0]
    home = line_home_seat(seats=seats, home_centre=71.6)
    assert home == round(71.6) - ((low + high) // 2 - root), (
        "home_seat must be the home minus the line's centre offset")
    assert home < round(71.6), "a line that sits above its root must seat that root below home"


def check_an_inverted_lead_sounds_the_mirror_not_the_subject() -> None:
    """MUST REJECT the forward line: an inversion entry's lead sounds the subject mirrored about
    its opening pitch, so a register plan handed the forward line places the wrong extent."""
    pair = a_pair(subject_degrees=[1, 2, 3, 1], subject_pitch_levels=[0, 1, 2, 0])
    degrees, levels = entry_line(pair=pair, treatment="inversion", voice_is_lead=True)
    assert levels == [0, -1, -2, 0], f"the mirror of [0,1,2,0] is [0,-1,-2,0], got {levels}"
    assert degrees != pair.subject_degrees, "the mirrored degrees must not be the subject's"
    forward, _ = entry_line(pair=pair, treatment="statement", voice_is_lead=True)
    assert forward == pair.subject_degrees, "a statement lead sounds the subject itself"


def check_voice_compass_is_the_voices_own_instrument() -> None:
    """Not the piece-wide union (#0079/A006): each hand is bounded by ITS keys."""
    scoring = a_scoring()
    assert voice_compass(scoring=scoring, voice=0) == (53, 89)
    assert voice_compass(scoring=scoring, voice=1) == (29, 65)
