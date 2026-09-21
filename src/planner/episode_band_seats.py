"""Where an EPISODE span may sit: its own band width, carried to a chord-root seat.

An entry's window is its line's exact extent (`entry_line_seats`), because an entry sounds the
subject and nothing else. An episode's is not knowable that way, and the attempt was made and
MEASURED before this: building the window from the skeleton across its reps gives a median width
of 5 semitones against a realised span of 9, and leaves **63%** of an episode's notes outside it
-- no better than the authored `_DEFAULT_REACH` placeholder's 65%. The skeleton does not predict
an episode's register; the FIGURATION does, and the figures are chosen at render time from a
vocabulary the plan cannot enumerate.

What bounds them is the band the renderers seat into -- `EpisodeSpec.register`, read by
`render_certified_arpeggio._register_frame`, `render_grids_register` and `render_seams`. So the
register authority's unit for an episode is the BAND, not the material, and this states it:
candidates are the local tonic's octaves at which the band fits the hand, and the window is the
band carried to each. Median width 12 against a realised span of 9, and 35% of notes outside --
the honest measure of how far the episode's own seat is from the one the plan would choose.

**The width is borrowed, and that is the shape of what is owed.** It comes from
`episode_planner_register._compute_register`, a SECOND arc interpolation the register authority
exists to replace: S3 is where the band is placed here and `EpisodeSpec.register` derives from
it, which moves notes and goes to the ear. Two numbers for that session: 27% of an episode's
notes fall outside its OWN band today, so the renderers overflow the bound they are given before
any plan is involved (#0518); and the residual 35% here is that 27% plus the disagreement S3
removes.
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
