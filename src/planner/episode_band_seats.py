"""Where an EPISODE span may sit: its own band, octave-shifted onto a chord-root seat.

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

**RE-CENTRING was the defect, and it is gone (#0515, 2026-09-22; five inventions, 74
episode-voices).** The paragraph above describes what this module used to do: take the band's
WIDTH and re-centre it on each root, which threw away the one thing about the band that was
measured. The band left where `_compute_register` put it has **20%** of an episode's notes
outside it; the same width re-centred on a root had **40%**. Nothing about the anchor recovered
it -- `frame.home` 40%, a band-centred home 30%, a glide-centred home 31%, and the BEST of the
candidates 23%, a ceiling no home reaches and still worse than not re-centring at all, because
the candidates are 12 apart and the window is 12 wide. The seat was quantised at the scale of the
claim.

The fix keeps BOTH things the seat space was bought for and costs neither: the seat is still a
chord root (so the ledger's reach row measures a register move and not a change of anchor
convention), the window is still the band's own width, and the band now keeps its PLACE. The
window is therefore asymmetric about its seat -- which is not a novelty but `entry_line_seats`'
own shape, where a line's true extent sits asymmetrically around its root. Neither encoded
contract moved: the width test and the chord-root test both still hold.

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
    """Every ``(root MIDI, lo, hi)`` at which *band* itself, octave-shifted onto that root, fits
    *compass*. Ascending. Empty when the band is wider than the hand.

    The band keeps its OWN place inside the octave; it is not re-centred on the root. That is the
    entry's construction exactly (`entry_line_seats.line_seats` seats a line at each octave and
    takes the pitches' true extent, asymmetric about the root), and the asymmetry is the point:
    the seat states WHICH octave, the window states what sounds there. Re-centring made the
    window symmetric about the root and threw the band's measured position away -- worth 20 points
    of the plan's honesty (#0515, 2026-09-22): the band left where it is has 20% of an episode's
    notes outside it, the same width re-centred on a root has 40%, and no choice of home recovers
    more than half of that because the candidates are 12 apart and the window is 12 wide. At the
    anchor octave the window IS the band, so the DP can state the register the episode actually
    occupies and still name a chord root for the seam to measure against."""
    low, high = band
    roots: list[int] = [_degree_octave_midi(degree=_TONIC_DEGREE, octave=octave, key=key)
                        for octave in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)]
    # The octave the band already sits in -- the root nearest its centre, compared doubled so the
    # midpoint stays exact in integers. Its window is the band unshifted.
    anchor: int = min(roots, key=lambda root: abs(2 * root - (low + high)))
    below, above = low - anchor, high - anchor
    out: list[tuple[int, int, int]] = []
    for root in roots:
        lo, hi = root + below, root + above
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
