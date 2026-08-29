"""Tessitura seating for the subject demonstration (midi.subject_demo).

Each demo section is seated by whole octaves so each voice lands near its clef centre
-- generic, no per-section tuning (octave transposition preserves every interval class
and the voice exchange). A subject has a MODE, not a key, so the demo renders in the
accidental-free canonical key of its mode -- C major or A minor.
"""
from fractions import Fraction

from theory.stack_seat import (
    BASS_CENTRE, TREBLE_CENTRE, best_shift, median, stack_octave_shifts,
)

# The certify derivative anchors (subject lower, CS a register under it): the exchange
# geometry in build_demo MUST match counterpoint.certify.exchange_shift, which seats the
# CS at this anchor + the diatonic shift. seat_section re-centres afterwards, so the
# absolute octaves are neutral -- only the anchor DIFFERENCE and the shift reach verticals.
SUBJECT_ANCHOR_OCT: int = 3
CS_ANCHOR_OCT: int = 2

# Clef centres (TREBLE_CENTRE / BASS_CENTRE), the median helper and the N-voice octave-seat
# now live in theory.stack_seat -- the ONE home of the seating geometry the 2-voice demo and
# the triple certifier share (design S8), so the two never drift on where a voice's clef sits.

# The mechanical base velocity per role: the subject (lead) louder than its partner.
V_LEAD: int = 72
V_FOLLOW: int = 58

# The demo assigns each section's LEAD line (the subject, or the reference voice of a
# transform) to channel 0 and its partner (the countersubject / follower) to channel 1,
# in every section (build_demo). A SOLO is therefore seated by ROLE, not by its own
# tessitura: the lead to treble, the partner to bass, so a voice keeps the SAME clef in
# its solo as in the upright pair (subject over CS) -- the ear tracks the subject in one
# register instead of watching it jump staves between the intro and the pair.
LEAD_CHANNEL: int = 0
FOLLOW_CHANNEL: int = 1

GAP_BARS: int = 1        # one bar of rest between sections, for the ear to segment them

# A raw demo event before seating: (onset, duration, midi, channel, velocity).
RawEvent = tuple[Fraction, Fraction, int, int, int]


def canonical_key(home_key: str) -> str:
    """The accidental-free canonical key of a subject's MODE: A minor for a minor
    subject, C major for a major one. A subject is transposition-invariant (degrees +
    pitch levels), so it has a mode, not a key; rendering it in the no-signature key of
    its mode keeps score and audio clean and identical."""
    return "Am" if str(home_key).endswith("m") else "C"


def seat_section(raw: list[RawEvent]) -> tuple[dict[int, str], dict[int, int]]:
    """Assign each channel a clef and a whole-octave shift, as (clef_by_channel,
    shift_by_channel). Duet: higher-median voice -> treble, lower -> bass, and EACH voice
    is centred on ITS OWN clef (not the pair as a group), so the two tessituras always sit
    a clear register apart -- they never overlap or crowd, and each role keeps a stable
    register across every section (the subject does not hop octaves from one exchange to
    the next). A voice wider than the treble/bass gap is octave-transposed further until
    it clears. Solo: by ROLE -- the LEAD_CHANNEL (subject) to treble, its partner to bass
    -- so a voice keeps the clef it holds in the upright pair."""
    chans: list[int] = sorted({e[3] for e in raw})
    pitches: dict[int, list[int]] = {c: [e[2] for e in raw if e[3] == c] for c in chans}

    if len(chans) == 2:
        # Sort the two DISTINCT channels by median, tie-broken by channel number, so
        # hi != lo even when both voices share a median (e.g. a subject vs its mirror
        # inversion at the same octave). max/min by median alone both pick chans[0] on a
        # tie, collapsing the clef map to one entry and dropping the other channel.
        lo, hi = sorted(chans, key=lambda c: (median(pitches[c]), c))
        clef: dict[int, str] = {hi: "treble", lo: "bass"}
        shift_by: dict[int, int] = {
            hi: best_shift(pitches[hi], TREBLE_CENTRE),
            lo: best_shift(pitches[lo], BASS_CENTRE),
        }
        # Guarantee separation even for a voice wider than the clef gap: raise the treble
        # voice by whole octaves until its lowest note clears the bass voice's highest.
        overlap: int = (max(pitches[lo]) + shift_by[lo]) - (min(pitches[hi]) + shift_by[hi])
        if overlap >= 0:
            shift_by[hi] += 12 * (overlap // 12 + 1)
        return clef, shift_by
    if len(chans) >= 3:
        # An N-voice stack (the triple, design S8): the per-clef octave-seat is
        # theory.stack_seat, the ONE geometry the certifier shares -- so the demo and the
        # certified arrangement never diverge. The clefs read off the seated medians.
        shift_by = stack_octave_shifts(pitches_by_key=pitches)
        mid_centre: float = (TREBLE_CENTRE + BASS_CENTRE) / 2  # lawcheck: L028 midpoint of two MIDI centres, same unit
        clef = {c: ("treble" if median(pitches[c]) + shift_by[c] >= mid_centre else "bass")
                for c in chans}
        return clef, shift_by
    c0: int = chans[0]
    name: str = "treble" if c0 == LEAD_CHANNEL else "bass"
    centre: int = TREBLE_CENTRE if name == "treble" else BASS_CENTRE
    return {c0: name}, {c0: best_shift(pitches[c0], centre)}
