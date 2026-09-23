"""Tests for the default subject DEMONSTRATION renderer (midi.subject_demo).

build_demo must lay out one section per capability the pair carries (subject / CS /
upright / an EXCHANGE per certified interval / a direct and a mirror stretto per certified
offset, the leader playing its composed line into cs1's tail / the inverted subject),
render every note in the accidental-free canonical key of the pair's mode -- its naturals,
plus in MINOR the melodic raise theory.leading_tone warrants on degrees 6 and 7 and nothing
else -- and seat each section for tessitura.
"""
import dataclasses
from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from common.note_event import NoteEvent
from common.testing.dto_builders import a_brief
from midi.subject_demo import DemoTimeline, build_demo, canonical_key
from midi.subject_demo_seat import FOLLOW_CHANNEL, LEAD_CHANNEL, seat_section

_WHITE: frozenset[int] = frozenset({0, 2, 4, 5, 7, 9, 11})
# F# and G#: the raised submediant and leading tone of the canonical A minor -- the ONLY
# non-natural pitch classes any demonstration may sound (theory.leading_tone).
_RAISED_IN_A_MINOR: frozenset[int] = frozenset({6, 8})
# A subject rising to the octave: it reaches degree 7 from below (so the leading tone is
# raised) through degree 6 (so the melodic-minor 6th is raised with it).
_RISING_DEGREES: list[int] = [1, 2, 3, 4, 5, 6, 7, 1]
_RISING_LEVELS: list[int] = [0, 1, 2, 3, 4, 5, 6, 7]


def _pair(*, home_key: str = "C") -> GeneratedSubjectPair:
    """A small, self-consistent pair invertible at 8/10/12 with one viable stretto."""
    deg = [1, 2, 3, 4, 5, 4, 3, 2]
    dur = [Fraction(1, 8)] * len(deg)
    pl = [d - deg[0] for d in deg]
    cs_deg = [3, 4, 5, 4, 3, 2, 3, 4]
    cs_pl = [d - cs_deg[0] for d in cs_deg]
    return GeneratedSubjectPair(
        subject_degrees=deg, subject_durations=dur,
        answer_degrees=deg, answer_durations=dur, answer_type="real",
        cs1_degrees=cs_deg, cs1_durations=dur,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=pl, cs1_pitch_levels=cs_pl, cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=3, fortspinnung_end=len(deg),
                           kadenz_end=len(deg), codetta_end=None),
        home_key=home_key, metre=(4, 4), cs1_transform="counterpoint_solver",
        invertible_at=(8, 10, 12),
        inversion_shifts=((8, 14), (10, 16), (12, 18)),
        stretto_offsets=((Fraction(1, 8), 0.5, 0.8),),
    )


def _rising_pair(*, home_key: str) -> GeneratedSubjectPair:
    """*_pair* with a subject rising to the octave -- the fixture that exercises the minor
    melodic raise (the plain pair's line stops at degree 5, so it never reaches it)."""
    return dataclasses.replace(
        _pair(home_key=home_key), subject_degrees=_RISING_DEGREES,
        subject_pitch_levels=_RISING_LEVELS, answer_degrees=_RISING_DEGREES)


def check_canonical_key_is_mode_not_key() -> None:
    assert canonical_key("C") == "C" and canonical_key("Eb") == "C"      # any major -> C
    assert canonical_key("Cm") == "Am" and canonical_key("F#m") == "Am"  # any minor -> A minor


def check_build_demo_lays_out_every_capability() -> None:
    labels = [lab for _pos, lab in build_demo(_pair(), a_brief(seed=0)).markers]
    assert labels[0] == "1. Subject", labels
    assert any(l.split(". ", 1)[1] == "Countersubject" for l in labels), labels
    assert any("Upright" in l for l in labels), labels
    for iv in (8, 10, 12):                       # one exchange per certified interval
        assert any(f"Invertible @ {iv} " in l for l in labels), (iv, labels)
    assert any("Direct stretto @ 1/8" in l for l in labels), labels   # from the offset given
    assert labels[-1].endswith("Subject inverted (mirror)"), labels   # the inverted theme, last


def check_a_10_12_only_pair_skips_the_octave_exchange() -> None:
    """A grail need not invert at the octave; the demo renders only the CERTIFIED
    intervals, so a 10th-&-12th pair has no `Invertible @ 8` section."""
    pair = dataclasses.replace(_pair(), invertible_at=(10, 12),
                               inversion_shifts=((10, 16), (12, 18)))
    labels = [lab for _pos, lab in build_demo(pair, a_brief(seed=0)).markers]
    assert not any("Invertible @ 8 " in l for l in labels), labels
    assert any("Invertible @ 10 " in l for l in labels), labels


def check_demo_pitches_are_the_canonical_key_naturals() -> None:
    """A major demo is entirely white; a minor demo adds ONLY the raises theory.leading_tone
    warrants -- F# and G#, no other accidental. This pair reaches the raisable degrees in
    its EXCHANGE sections, where the CS is shifted up a 10th and a 12th.

    (Until stage E no demo sounded any raise, and this test asserted all-white for both
    modes; it has been red since, which is how the score writer -- whose speller still
    knew only white notes -- came to assert out mid-sweep.)"""
    major = {e.pitch % 12 for e in build_demo(_pair(home_key="C"), a_brief(seed=0)).events}
    assert not major - _WHITE, sorted(major)
    minor = {e.pitch % 12 for e in build_demo(_pair(home_key="Cm"), a_brief(seed=0)).events}
    assert minor - _WHITE == _RAISED_IN_A_MINOR, sorted(minor)


def check_a_minor_subject_rising_to_the_octave_sounds_its_leading_tone() -> None:
    """The rule's primary clause, on the SUBJECT line rather than a shifted CS: a degree 7
    reached from below is the raised leading tone, and the degree 6 stepping up into it is
    raised with it (the melodic-minor ascent). The same line in major sounds no alteration."""
    heard = {e.pitch % 12 for e in build_demo(_rising_pair(home_key="Cm"),
                                              a_brief(seed=0)).events}
    assert heard - _WHITE == _RAISED_IN_A_MINOR, sorted(heard)
    major = {e.pitch % 12 for e in build_demo(_rising_pair(home_key="C"),
                                              a_brief(seed=0)).events}
    assert not major - _WHITE, sorted(major)


def check_seat_section_pulls_a_high_solo_into_compass() -> None:
    """A solo far too high is shifted DOWN by whole octaves into a normal compass
    (the clef is role-fixed -- a lead solo on channel 0 seats to treble -- and only the
    octave shift is fitted). The shift is returned per channel."""
    raw = [(Fraction(0), Fraction(1, 4), 100, 0, 60),
           (Fraction(1, 4), Fraction(1, 4), 103, 0, 60)]   # ~E7/G7, far too high
    clef, shift = seat_section(raw)
    assert len(clef) == 1, clef                            # a solo seats to one staff
    assert shift[0] < 0, shift                             # pulled down
    assert 40 <= 100 + shift[0] and 103 + shift[0] <= 85, shift


def check_seat_section_octave_separates_overlapping_voices() -> None:
    """Two voices written in the SAME register (e.g. a subject vs its mirror inversion)
    must not overlap in tessitura: the treble voice is octave-transposed UP until its
    lowest note clears the bass voice's highest. Falsifier for the mirror-stretto muddle."""
    raw = [(Fraction(0), Fraction(1, 4), 60, 0, 72),   # channel 0: C4..G4
           (Fraction(1, 4), Fraction(1, 4), 67, 0, 72),
           (Fraction(0), Fraction(1, 4), 59, 1, 58),   # channel 1: B3..F4 -- overlaps ch0
           (Fraction(1, 4), Fraction(1, 4), 65, 1, 58)]
    clef, shift = seat_section(raw)
    hi = next(c for c, name in clef.items() if name == "treble")
    lo = next(c for c, name in clef.items() if name == "bass")
    hi_pitches = [p + shift[hi] for _o, _d, p, c, _v in raw if c == hi]
    lo_pitches = [p + shift[lo] for _o, _d, p, c, _v in raw if c == lo]
    assert min(hi_pitches) > max(lo_pitches), (clef, shift, hi_pitches, lo_pitches)


def check_seat_section_seats_a_solo_by_role_not_pitch() -> None:
    """A SOLO takes the clef of its ROLE, not its tessitura, so a voice keeps the clef it
    holds in the upright pair: the lead (channel 0 = subject) to treble even when its line
    sits low, its partner (channel 1) to bass even when its line sits high. This is the
    fix for the subject burying itself in the bass for its own solo while the CS floated
    up in the treble for hers."""
    low_lead = [(Fraction(0), Fraction(1, 4), 45, 0, 72),   # channel 0, A2 -- low
                (Fraction(1, 4), Fraction(1, 4), 48, 0, 72)]
    clef, _shift = seat_section(low_lead)
    assert clef == {0: "treble"}, clef                      # role wins over its low pitch
    high_follow = [(Fraction(0), Fraction(1, 4), 81, 1, 58),  # channel 1, A5 -- high
                   (Fraction(1, 4), Fraction(1, 4), 84, 1, 58)]
    clef, _shift = seat_section(high_follow)
    assert clef == {1: "bass"}, clef                        # role wins over its high pitch


def check_seat_section_splits_a_duet_across_the_staves() -> None:
    """Two voices -> higher median to treble, lower to bass."""
    raw = [(Fraction(0), Fraction(1, 4), 72, 0, 60),   # channel 0 higher
           (Fraction(0), Fraction(1, 4), 48, 1, 50)]   # channel 1 lower
    clef, _shift = seat_section(raw)
    assert clef == {0: "treble", 1: "bass"}, clef


# A countersubject with a QUARTER note on [5/8, 7/8): a 1/4 delay cuts cs1 at 3/4, through that
# note, so the leader's continuation opens on it TRUNCATED to an eighth (the slice is taken in
# time); a 1/2 delay cuts at 1/2, on a boundary, and the tail opens on a whole eighth.
_TAIL_CS_DEGREES: list[int] = [3, 4, 5, 4, 3, 2, 3]
_TAIL_CS_DURATIONS: list[Fraction] = [Fraction(1, 8)] * 5 + [Fraction(1, 4), Fraction(1, 8)]
_TAIL_CS_LEVELS: list[int] = [0, 1, 2, 1, 0, -1, 0]
_DIRECT_DELAY: Fraction = Fraction(1, 4)
_MIRROR_DELAY: Fraction = Fraction(1, 2)
# The widest join into the companion line, a fourth, in semitones (counterpoint.stretto_tail).
_FOURTH_SEMITONES: int = 5


def _stretto_pair() -> GeneratedSubjectPair:
    """*_pair* with the countersubject above and a certified direct AND mirror stretto."""
    return dataclasses.replace(
        _pair(), cs1_degrees=_TAIL_CS_DEGREES, cs1_durations=_TAIL_CS_DURATIONS,
        cs1_pitch_levels=_TAIL_CS_LEVELS,
        stretto_offsets=((_DIRECT_DELAY, 0.75, 0.8),),
        inversion_stretto_offsets=((_MIRROR_DELAY, 0.5, 0.8),))


def _section_channel(tl: DemoTimeline, label: str,
                     channel: int) -> tuple[Fraction, list[NoteEvent]]:
    """(section start, the section's events on *channel* in onset order) for the one section
    whose label contains *label*."""
    starts: list[Fraction] = [pos for pos, _lab in tl.markers] + [tl.pos]
    hits: list[int] = [i for i, (_pos, lab) in enumerate(tl.markers) if label in lab]
    assert len(hits) == 1, (label, tl.markers)
    lo, hi = starts[hits[0]], starts[hits[0] + 1]
    return lo, sorted((e for e in tl.events if lo <= e.onset < hi and e.channel == channel),
                      key=lambda e: e.onset)


def _expected_tail(delay: Fraction) -> tuple[list[Fraction], int]:
    """cs1's last *delay* of time, walked back from its end: (durations, notes in it)."""
    out: list[Fraction] = []
    left: Fraction = delay
    for dur in reversed(_TAIL_CS_DURATIONS):
        if left <= 0:
            break
        out.insert(0, min(dur, left))
        left -= dur
    return out, len(out)


def check_a_stretto_leader_plays_its_statement_then_cs1s_tail() -> None:
    """Both stretto sections' LEADER plays the composed lead line (W7 spec section 7): the whole
    subject, then cs1's tail over the follower's overhang -- so it sounds for span + delay, the
    window the certifier judged. The tail's rhythm is cs1's last `delay` (its first note cut in
    time), its pitches are cs1's own notes moved by whole octaves, and it joins the subject by at
    most a fourth. Must-reject: the bare-subject leader, which stops at the subject's span."""
    pair = _stretto_pair()
    tl = build_demo(pair, a_brief(seed=0))
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    _cs_lo, cs_solo = _section_channel(tl, "2. Countersubject", FOLLOW_CHANNEL)
    for label, delay in (("Direct stretto", _DIRECT_DELAY), ("Mirror stretto", _MIRROR_DELAY)):
        lo, lead = _section_channel(tl, label, LEAD_CHANNEL)
        sounding: Fraction = sum((e.duration for e in lead), Fraction(0))
        assert sounding > span, (label, sounding, span)            # the bare statement fails here
        assert sounding == span + delay, (label, sounding, span, delay)
        assert lead[-1].onset + lead[-1].duration - lo == span + delay, label   # no gap
        n: int = len(pair.subject_degrees)
        assert [e.duration for e in lead[:n]] == list(pair.subject_durations), label
        tail_durs, k = _expected_tail(delay)
        tail = lead[n:]
        assert [e.duration for e in tail] == tail_durs, (label, [e.duration for e in tail])
        moved: set[int] = {t.pitch - c.pitch for t, c in zip(tail, cs_solo[-k:])}
        assert len(moved) == 1 and next(iter(moved)) % 12 == 0, (label, moved)
        assert abs(tail[0].pitch - lead[n - 1].pitch) <= _FOURTH_SEMITONES, label


def check_seat_section_breaks_a_median_tie_without_dropping_a_voice() -> None:
    """Two voices sharing a median (e.g. a subject vs its mirror inversion at the same
    octave, as a mirror stretto seats) must still land on two DISTINCT clefs. The tie is
    broken by channel number -- lower channel to bass. A max/min-by-median seater picks
    the same channel for both, collapsing the clef map and raising KeyError on the other."""
    raw = [(Fraction(0), Fraction(1, 4), 62, 0, 60),   # channel 0, median 62
           (Fraction(0), Fraction(1, 4), 62, 1, 58)]   # channel 1, same median
    clef, _shift = seat_section(raw)
    assert clef == {1: "treble", 0: "bass"}, clef
