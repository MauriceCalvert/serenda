"""Tessitura seating for the subject demonstration (midi.subject_demo).

Each demo section is seated by whole octaves so each voice lands near its clef centre
-- generic, no per-section tuning (octave transposition preserves every interval class
and the voice exchange). A subject has a MODE, not a key, so the demo renders in the
accidental-free canonical key of its mode -- C major or A minor.
"""
from fractions import Fraction

# The certify derivative anchors (subject lower, CS a register under it): the exchange
# geometry in build_demo MUST match counterpoint.certify.exchange_shift, which seats the
# CS at this anchor + the diatonic shift. seat_section re-centres afterwards, so the
# absolute octaves are neutral -- only the anchor DIFFERENCE and the shift reach verticals.
SUBJECT_ANCHOR_OCT: int = 3
CS_ANCHOR_OCT: int = 2

# Clef centres (middle-line MIDI): treble = B4, bass = D3.
TREBLE_CENTRE: int = 71
BASS_CENTRE: int = 50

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


def _median(xs: list[int]) -> float:
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2  # lawcheck: L028 mean of two MIDI pitches, same unit


def seat_section(raw: list[RawEvent]) -> tuple[dict[int, str], dict[int, int]]:
    """Assign each channel a clef and a whole-octave shift, as (clef_by_channel,
    shift_by_channel). Duet: higher-median voice -> treble, lower -> bass, both centred
    by ONE group shift, THEN the treble voice raised by whole octaves until its lowest
    note clears the bass voice's highest -- the two tessituras never overlap (octave
    transpose), so the two lines stay legible even where they were written in the same
    register (e.g. a subject vs its mirror inversion). Solo: by ROLE -- the LEAD_CHANNEL
    (subject) to treble, its partner to bass -- so a voice keeps the clef it holds in the
    upright pair rather than jumping staves between its solo and the pair."""
    chans: list[int] = sorted({e[3] for e in raw})
    pitches: dict[int, list[int]] = {c: [e[2] for e in raw if e[3] == c] for c in chans}

    def best_shift(centres: list[tuple[int, int]]) -> int:
        s: float = sum(centre - m for m, centre in centres) / len(centres)
        return 12 * round(s / 12)

    if len(chans) == 2:
        # Sort the two DISTINCT channels by median, tie-broken by channel number, so
        # hi != lo even when both voices share a median (e.g. a subject vs its mirror
        # inversion at the same octave). max/min by median alone both pick chans[0] on a
        # tie, collapsing the clef map to one entry and dropping the other channel.
        lo, hi = sorted(chans, key=lambda c: (_median(pitches[c]), c))
        clef: dict[int, str] = {hi: "treble", lo: "bass"}
        centres: list[tuple[int, int]] = [
            (m, TREBLE_CENTRE if clef[c] == "treble" else BASS_CENTRE)
            for c in chans for m in pitches[c]
        ]
        shift: int = best_shift(centres)
        shift_by: dict[int, int] = {hi: shift, lo: shift}
        # Octave-transpose the treble voice up until it clears the bass voice: no
        # tessitura overlap. (The group shift cancels, so the raw ranges decide.)
        overlap: int = max(pitches[lo]) - min(pitches[hi])
        if overlap >= 0:
            shift_by[hi] = shift + 12 * (overlap // 12 + 1)
        return clef, shift_by
    c0: int = chans[0]
    name: str = "treble" if c0 == LEAD_CHANNEL else "bass"
    centre: int = TREBLE_CENTRE if name == "treble" else BASS_CENTRE
    return {c0: name}, {c0: best_shift([(m, centre) for m in pitches[c0]])}
