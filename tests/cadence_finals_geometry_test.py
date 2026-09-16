"""Tests for the retrieval geometry (cadence.finals_geometry).

The load-bearing property is #0352's: a stratum samples the SOUNDING pitch at every attack, so a
note held across k attacks is sampled k times, and emitting one note per sample re-articulates it as
k repeated attacks. `strata_from_window` rejoins the samples of one note -- keyed on the note's
IDENTITY, never on pitch equality, so a pitch Bach genuinely strikes twice stays two notes.

The second is #0394's: a stratum is an envelope, not a voice. Where the soprano rests or an inner
voice crosses above it, the top stratum takes the inner voice's notes, and the join is a leap Bach
never wrote. A two-voice close therefore reads `landing_voice_lines` -- the voices that sound the
top and bottom of the final sonority, each read whole -- which is the strata wherever those keep to
one voice.

Every property ships with the case it must REJECT: a rejoin that never refuses to rejoin would be a
blind pitch-coalescer, which is precisely the wrong fix.
"""

from cadence.finals_geometry import (
    identified_verticals,
    landing_voice_lines,
    pair_distinctness,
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


# --- the landing voices (#0394) --------------------------------------------------------------

def _flat(voices: list) -> list:
    """The window of a per-voice fixture, as the strata read it."""
    return [note for line in voices for note in line]


# The soprano RESTS for the first quarter while an inner brise voice runs ABOVE where it will enter
# (BWV 990's shape, the #0394 repro): the inner voice's C6 and D5 are the top sounding pitches there.
_SOPRANO_ENTERS_LATE: list = [
    [(0.25, 0.75, 76)],                                                  # soprano: E5 from beat 2
    [(0.0, 0.125, 84), (0.125, 0.125, 74), (0.25, 0.25, 67), (0.5, 0.5, 64)],  # inner voice
    [(0.0, 1.0, 48)],                                                    # bass
]


def check_the_top_stratum_splices_a_resting_soprano() -> None:
    """The defect, asserted so a regression to the strata cannot pass silently: the top stratum
    begins on the INNER voice's C6 and D5 and only then joins the soprano."""
    top, _bottom = strata_from_window(_flat(_SOPRANO_ENTERS_LATE), 2)
    assert [m for _o, _d, m in top] == [84, 74, 76], top


def check_the_landing_soprano_is_one_voice() -> None:
    """The fix: the soprano is the voice sounding the top of the final sonority, read whole, so it
    carries only its own E5 -- no inner-voice note, no fabricated drop into it."""
    soprano, bass = landing_voice_lines(_SOPRANO_ENTERS_LATE)
    assert soprano == ((0.25, 0.75, 76),), soprano
    assert bass == ((0.0, 1.0, 48),), bass


def check_a_crossing_inner_voice_stays_out_of_the_soprano() -> None:
    """An inner voice that crosses ABOVE a sounding soprano for one attack is the top stratum there,
    and not part of the landing soprano."""
    voices: list = [
        [(0.0, 0.5, 72), (0.5, 0.5, 71), (1.0, 1.0, 72)],   # soprano C5 B4 C5
        [(0.0, 0.25, 67), (0.25, 0.25, 74), (0.5, 1.5, 67)],  # inner voice jumps to D5 over C5
        [(0.0, 1.0, 43), (1.0, 1.0, 48)],                    # bass G2 C3
    ]
    top, _bottom = strata_from_window(_flat(voices), 2)
    assert 74 in [m for _o, _d, m in top], top               # the strata take the crossing D5
    soprano, _bass = landing_voice_lines(voices)
    assert [m for _o, _d, m in soprano] == [72, 71, 72], soprano


def check_landing_voices_are_the_strata_when_voices_keep_their_places() -> None:
    """Identity: where no voice rests under or crosses the outer pair, the landing voices ARE the
    strata -- the byte-identity every unspliced final relies on."""
    voices: list = [
        [(0.0, 0.5, 76), (0.5, 0.5, 74), (1.0, 1.0, 72)],
        [(0.0, 1.0, 67), (1.0, 1.0, 64)],
        [(0.0, 0.5, 48), (0.5, 0.5, 43), (1.0, 1.0, 36)],
    ]
    assert landing_voice_lines(voices) == strata_from_window(_flat(voices), 2)


def check_a_keyboard_hand_reduces_inside_itself() -> None:
    """A polyphonic hand (one actuator playing a chord) gives the soprano its OWN top note: the G4
    under the E5 stays out of the line."""
    voices: list = [
        [(0.0, 0.5, 72), (0.5, 0.5, 76), (0.5, 0.5, 67)],   # right hand: C5, then E5 over G4
        [(0.0, 1.0, 48)],
    ]
    soprano, _bass = landing_voice_lines(voices)
    assert [m for _o, _d, m in soprano] == [72, 76], soprano


def check_a_one_voice_resolution_has_no_pair() -> None:
    """Must reject: the bass has stopped and ONE voice sounds the whole final sonority (its chord's
    top and bottom), so there is no two-voice close to read."""
    voices: list = [
        [(0.0, 1.0, 72), (0.5, 0.5, 60)],   # a hand holding C5, adding C4 at the resolution
        [(0.0, 0.5, 48)],                   # bass ends before the last attack
    ]
    assert landing_voice_lines(voices) is None


def check_pair_distinctness_of_the_strata_is_the_stored_measure() -> None:
    """For the window-wide strata it is the miner's own `distinctness` (top != bottom per attack of
    the verticals) -- which is why an unspliced final's verdict cannot move."""
    vert = verticals(_flat(_SOPRANO_ENTERS_LATE))
    stored: float = sum(1 for _o, _s, p in vert if p[0] != p[-1]) / len(vert)
    lines = strata_from_window(_flat(_SOPRANO_ENTERS_LATE), 2)
    assert pair_distinctness(_SOPRANO_ENTERS_LATE, lines) == stored == 1.0


def check_pair_distinctness_sees_a_silent_landing_voice() -> None:
    """Must reject what the verticals cannot see: the landing soprano is silent for 2 of the window's
    4 attacks, so the drawn pair is distinct at only half of them."""
    lines = landing_voice_lines(_SOPRANO_ENTERS_LATE)
    assert pair_distinctness(_SOPRANO_ENTERS_LATE, lines) == 0.5
