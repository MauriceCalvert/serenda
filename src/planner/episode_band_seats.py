"""Where an EPISODE span may sit: its own band width, carried to a chord-root seat.

An entry's window is its line's exact extent (`entry_line_seats`), because an entry sounds the
subject and nothing else. An episode's is not knowable that way, and the attempt was made and
MEASURED before this: building the window from the skeleton across its reps gives a median width
of 5 semitones against a realised span of 9, and leaves **63%** of an episode's notes outside it
-- no better than the authored `_DEFAULT_REACH` placeholder's 65%. The skeleton does not predict
an episode's register; the FIGURATION does, and the figures are chosen at render time from a
vocabulary the plan cannot enumerate.

The nearest plan-time bound is the band -- `EpisodeSpec.register`, which `render_grids_register`
and `render_seams` seat into and which the certified arpeggio takes as its FALLBACK. (The arpeggio
itself follows a band interpolated between the voice's realised seam pitches, which is #0518's
subject and S3's real content; it is not statable at plan time until that interpolation is
planned.) So the register authority's unit for an episode is the BAND, not the material:
candidates are the local tonic's octaves at which the band fits the hand, and the window is the
band carried to each. Median width 12 against a realised span of 9, and 35% of notes outside --
the honest measure of how far the episode's own seat is from the one the plan would choose.

**What CARRYING costs, measured (#0515, 2026-09-22; five inventions, 74 episode-voices).** The
band left where `_compute_register` put it is 20% outside; the SAME width carried here is 40%.
The candidates are one per tonic octave -- 12 apart, against a window 12 wide -- so the seat is
quantised at the scale of the claim, and the best of them is 23%, which is the ceiling on ANY
home and still worse than not carrying at all. Every home was tried against it and none reaches
that ceiling: `frame.home` 40%, a band-centred home 30%, a glide-centred home 31%. So the width
above is honest and its ANCHOR is not, and the 35%/40% is the cost of one space for both span
kinds -- a price, not an accident. Whoever changes it gives up that shared space or stops
borrowing the band's width; a home swap alone is measured and refused.

**The width is borrowed, and that is the shape of what is owed.** It comes from
`episode_planner_register._compute_register`, a SECOND arc interpolation the register authority
exists to replace. S3's real content turned out to be #0518: the certified arpeggio -- 330 of 356
apportioned episode bar-voices -- seats itself between the voice's REALISED arrival and departure
pitches, the one seating `register_authority.md` S7 rejects by name, so an episode's true window
is not statable at plan time until that interpolation is planned from the DP's own chain. The 26%
of episode notes outside this band is the measure of that, not of an overflow.
"""
from common.domain import EpisodeSpec, Scoring
from planner.entry_line_seats import voice_compass
from planner.entry_planner_octaves import (MIDI_OCTAVE_MAX, MIDI_OCTAVE_MIN, _degree_octave_midi)

_TONIC_DEGREE: int = 1


def band_seats(
    *, band: tuple[int, int], key: str, compass: tuple[int, int],
) -> tuple[tuple[int, int, int], ...]:
    """Every ``(root MIDI, lo, hi)`` at which *band*'s width, centred on that root, fits
    *compass*. Ascending. Empty when the band is wider than the hand."""
    low, high = band
    width: int = high - low
    below: int = width // 2
    out: list[tuple[int, int, int]] = []
    for octave in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        root: int = _degree_octave_midi(degree=_TONIC_DEGREE, octave=octave, key=key)
        lo, hi = root - below, root + width - below
        if compass[0] <= lo and hi <= compass[1]:
            out.append((root, lo, hi))
    return tuple(out)


def episode_bands(
    *, episode: EpisodeSpec, scoring: Scoring,
) -> dict[int, tuple[tuple[int, int, int], ...]]:
    """Per voice, the seats its episode's band admits. Refuses by name (L030) rather than
    clamping a band the hand cannot hold."""
    out: dict[int, tuple[tuple[int, int, int], ...]] = {}
    for voice, band in sorted(episode.register.items()):
        compass = voice_compass(scoring=scoring, voice=voice)
        seats = band_seats(band=band, key=episode.from_key, compass=compass)
        assert seats, (
            f"episode at bar {episode.start_bar}, voice {voice}: its {band[1] - band[0]}-semitone "
            f"band fits no tonic octave of {episode.from_key!r} inside the instrument {compass}")
        out[voice] = seats
    return out
