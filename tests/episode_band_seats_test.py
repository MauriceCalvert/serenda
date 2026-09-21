"""Where an episode span may sit (#0515 / register_authority.md S3).

An episode's window is the width of the band its renderers seat into, carried to a chord-ROOT
seat -- the entry's space, so the seam between them measures a register move and not a change of
anchor convention. The must-reject fixtures are the three ways that can go wrong: a band the hand
cannot hold (refused by name, never clamped), a seat that is not a root, and a window that is the
MATERIAL's width rather than the band's -- the design this replaced, whose skeleton-built window
came out 5 semitones wide against a 9-semitone realised span.
"""
import pytest

from common.testing.dto_builders import a_scoring
from planner.entry_planner_octaves import _degree_octave_midi
from planner.episode_band_seats import band_seats, episode_bands
from tests.register_events_test import _episode


def check_every_seat_holds_the_whole_band_inside_the_compass() -> None:
    seats = band_seats(band=(61, 75), key="C", compass=(53, 89))
    assert seats, "a 14-semitone band must seat somewhere on a 36-semitone hand"
    for root, lo, hi in seats:
        assert 53 <= lo and hi <= 89, f"seat {root} claims [{lo},{hi}], outside 53-89"
        assert hi - lo == 75 - 61, "the window keeps the band's own width at every seat"


def check_the_seat_is_a_chord_root() -> None:
    """One seat space with the entry span, or the ledger's reach row between them measures a
    change of anchor convention instead of a register move."""
    roots = {_degree_octave_midi(degree=1, octave=o, key="G") for o in range(1, 8)}
    for root, _lo, _hi in band_seats(band=(61, 75), key="G", compass=(53, 89)):
        assert root in roots, f"{root} is not a G"


def check_a_band_wider_than_the_hand_seats_nowhere() -> None:
    """MUST REJECT: no clamped placement. A band the compass cannot hold has no seat, and the
    caller refuses by name (L030)."""
    assert band_seats(band=(40, 90), key="C", compass=(60, 72)) == ()


def check_episode_bands_refuses_by_name() -> None:
    """The refusal names the episode, the voice, the band's width and the compass -- a seat that
    silently narrowed the band would make the window a fiction again."""
    episode = _episode(exchange_at=None)
    wide = type(episode)(**{**episode.__dict__, "register": {0: (0, 127), 1: (0, 127)}})
    with pytest.raises(AssertionError, match="fits no tonic octave"):
        episode_bands(episode=wide, scoring=a_scoring())


def check_the_window_is_the_bands_width_not_the_materials() -> None:
    """MUST REJECT the skeleton route (measured and refuted): a window built from the skeleton
    across its reps came out 5 semitones wide against a 9-semitone realised span and left 63% of
    an episode's notes outside it, no better than the authored placeholder's 65%. The figuration
    reaches past the skeleton it decorates, and what bounds it is the band."""
    episode = _episode(exchange_at=None)
    seated = episode_bands(episode=episode, scoring=a_scoring())
    for voice, seats in seated.items():
        planned = episode.register[voice]
        for _root, lo, hi in seats:
            assert hi - lo == planned[1] - planned[0], (
                f"voice {voice} window {hi - lo} wide, band {planned[1] - planned[0]}")
