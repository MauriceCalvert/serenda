"""Tests for the retrieval geometry (cadence.finals_geometry).

The load-bearing property is #0352's: a stratum samples the SOUNDING pitch at every attack, so a
note held across k attacks is sampled k times, and emitting one note per sample re-articulates it as
k repeated attacks. `strata_from_window` rejoins the samples of one note -- keyed on the note's
IDENTITY, never on pitch equality, so a pitch Bach genuinely strikes twice stays two notes.

Every property ships with the case it must REJECT: a rejoin that never refuses to rejoin would be a
blind pitch-coalescer, which is precisely the wrong fix.
"""

from cadence.finals_geometry import (
    identified_verticals,
    strata_from_window,
    verticals,
    voice_lines,
)

# A moving upper line over a bass held for the whole bar: 4 attacks, one held bass note.
_HELD_BASS: list = [
    (0.0, 1.0, 48),
    (0.0, 0.25, 72), (0.25, 0.25, 71), (0.5, 0.25, 69), (0.75, 0.25, 67),
]


def check_a_held_note_is_one_note_not_one_per_attack() -> None:
    """#0352: the bass sounds through 4 attacks; it is ONE note spanning them, not 4 re-attacks."""
    _hi, lo = strata_from_window(_HELD_BASS, 2)
    assert lo == ((0.0, 1.0, 48),), lo


def check_the_flattened_reduction_would_have_re_articulated_it() -> None:
    """The must-reject: sampling alone (what the stored verticals can express) gives the bass back
    once PER ATTACK -- 4 identical entries. This is the defect, asserted so the fix cannot silently
    regress to it."""
    sampled: list = [pitches[-1] for _o, _s, pitches in verticals(_HELD_BASS)]
    assert sampled == [48, 48, 48, 48], sampled
    _hi, lo = strata_from_window(_HELD_BASS, 2)
    assert len(lo) == 1 < len(sampled)


def check_genuinely_repeated_notes_are_not_rejoined() -> None:
    """The discriminator a blind pitch-coalescer fails: the bass STRIKES 48 four times against the
    same moving upper line. Identity differs at every attack, so all four survive."""
    struck: list = [(t / 4, 0.25, 48) for t in range(4)] + [
        (0.0, 0.25, 72), (0.25, 0.25, 71), (0.5, 0.25, 69), (0.75, 0.25, 67)]
    _hi, lo = strata_from_window(struck, 2)
    assert len(lo) == 4, lo
    assert all(m == 48 for _o, _d, m in lo)


def check_a_partly_held_bass_splits_at_the_restrike() -> None:
    """Held for two attacks, struck again, held for two more: two notes, not one and not four."""
    window: list = [(0.0, 0.5, 48), (0.5, 0.5, 48),
                    (0.0, 0.25, 72), (0.25, 0.25, 71), (0.5, 0.25, 69), (0.75, 0.25, 67)]
    _hi, lo = strata_from_window(window, 2)
    assert lo == ((0.0, 0.5, 48), (0.5, 0.5, 48)), lo


def check_every_line_spans_the_whole_window() -> None:
    """Rejoining moves no time: each stratum still tiles the window exactly."""
    for line in strata_from_window(_HELD_BASS, 2):
        assert sum(d for _o, d, _m in line) == 1.0, line
        assert line[0][0] == 0.0


def check_a_short_vertical_doubles_the_bottom_line() -> None:
    """Where fewer pitches sound than there are strata, the missing lower lines take the bottom
    pitch -- a momentary doubling, never a dropped line -- and that doubling rejoins too."""
    window: list = [(0.0, 1.0, 60)]
    lines = strata_from_window(window, 3)
    assert lines == (((0.0, 1.0, 60),),) * 3, lines


def check_verticals_is_the_identified_projection() -> None:
    """`verticals` is `identified_verticals` with the identities dropped -- one window, one truth."""
    assert verticals(_HELD_BASS) == [
        (o, s, tuple(m for m, _i in pitched)) for o, s, pitched in identified_verticals(_HELD_BASS)]


def check_a_unison_keeps_both_notes_distinct() -> None:
    """Two voices on the SAME pitch are two identities, so the top and bottom strata each rejoin
    their own note rather than one note being read as both."""
    window: list = [(0.0, 0.5, 60), (0.0, 0.5, 60), (0.5, 0.5, 60), (0.5, 0.5, 60)]
    hi, lo = strata_from_window(window, 2)
    assert len(hi) == len(lo) == 2, (hi, lo)


def check_voice_lines_keeps_real_durations() -> None:
    """The >=3-voice source is unchanged by this: per-actuator lines already carry real notes."""
    rows: list = [(1, 0.0, 1.0, 48), (0, 0.0, 0.5, 72), (0, 0.5, 0.5, 71)]
    top, bass = voice_lines(rows)
    assert top == ((0.0, 0.5, 72), (0.5, 0.5, 71))
    assert bass == ((0.0, 1.0, 48),)
