"""Guard: an interweaving grammar (the imitative Form) needs each pair of ADJACENT parts'
instrument compass to overlap, else the parts are
pinned into separate octaves and the generator is forced into parallel perfects
(D013). `_assert_compass_overlap` fails fast BEFORE generation with a message that
names the offending pair -- no seed can rescue a compass mismatch. A grammar that
does not interweave (`min_voice_overlap_semitones = 0`) is skipped. Adjacent = consecutive
in the formation's vertical order WITHIN one body (`imitative_parts.vertical_order`; stage M4,
nvoice_parts.md S10.6 item 121): two players are never compared -- distinct bodies cross or
keep apart freely -- so every scoring here carries its formation.

The fixtures it must reject / accept (CLAUDE.md testing rule): one player's two hands that
share no band rejected, naming them and never the other player; violin over cello accepted;
oboe over a contrabass violone (0 st, two players) accepted since M4; a trio of three
players never compared; a non-interweaving grammar skipped. Refused by name: a scoring with
no formation, and a formation whose body order contradicts its part order (T1's).
"""
from dataclasses import replace

import pytest

from common.domain import Instrument, Scoring
from common.testing.dto_builders import a_brief, a_instrument, a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from driver_resolve import _assert_compass_overlap
from tests.formed_scoring import formed, with_bodies_reversed
from tests.genre_fixture import a_composable_genre


def _player(name: str, low: int, high: int, part: int) -> Instrument:
    """A single-line player on the body `player_<part + 1>` (duo_2 / trio_3's bodies)."""
    return a_instrument(name=name, sounding_low=low, sounding_high=high, body=f"player_{part + 1}")


def _pairing(hi: tuple[str, int, int], lo: tuple[str, int, int]) -> Scoring:
    return formed(a_scoring(assignments={0: _player(*hi, part=0), 1: _player(*lo, part=1)}), formation="duo_2")


def _trio(*lines: tuple[str, int, int]) -> Scoring:
    return formed(a_scoring(assignments={i: _player(*line, part=i) for i, line in enumerate(lines)}),
                  formation="trio_3")


def check_one_players_parts_that_share_no_band_are_rejected() -> None:
    # obbligato_1: a solo flute and one keyboard's two hands. The hands (one player) share
    # no band -> rejected, naming the hands; the solo (another player) is never compared.
    scoring = formed(a_scoring(assignments={
        0: a_instrument(name="flute", sounding_low=60, sounding_high=96, body="player_1"),
        1: a_instrument(name="right_hand", sounding_low=72, sounding_high=96, body="keyboard"),
        2: a_instrument(name="left_hand", sounding_low=30, sounding_high=50, body="keyboard")}),
        formation="obbligato_1")
    with pytest.raises(AssertionError) as exc:
        _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=scoring)
    msg: str = str(exc.value)
    assert "compass must overlap" in msg and "right_hand" in msg and "left_hand" in msg, msg
    assert "flute" not in msg, msg


def check_two_players_are_never_compared() -> None:
    # Stage M4: oboe (60-84) over a contrabass violone (26-60) share no band, but they are
    # two players -- distinct bodies cross or keep apart freely, so the duo composes.
    _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()),
                            scoring=_pairing(("oboe", 60, 84), ("violone", 26, 60)))  # no raise


def check_imitative_accepts_overlapping_compass() -> None:
    # violin (55-84) over cello (36-74): 19 st overlap -> interweaves fine.
    scoring = _pairing(("violin", 55, 84), ("cello", 36, 74))
    _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=scoring)  # no raise


def check_borderline_recorder_duo_overlap_passes() -> None:
    # recorder_alto (65-91) over recorder_bass (53-76): 11 st overlap, above the
    # 7-st floor -> viable, must NOT be rejected.
    scoring = _pairing(("recorder_alto", 65, 91), ("recorder_bass", 53, 76))
    _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=scoring)  # no raise


def check_non_interweaving_grammar_skips_the_check() -> None:
    # A grammar with min_voice_overlap_semitones = 0 (periodic: melody +
    # accompaniment, not interweaving) accepts even the 0-overlap pairing.
    scoring = _pairing(("oboe", 60, 84), ("violone", 26, 60))
    _assert_compass_overlap(
        brief=a_brief(genre=a_composable_genre(), composition_model="periodic"),
        scoring=scoring,
    )  # no raise


def check_three_players_are_never_compared() -> None:
    """Stage M4: trio_3 is three players, so even an adjacent pair that shares no band composes."""
    brief = a_brief(genre=a_composable_genre())
    _assert_compass_overlap(brief=brief, scoring=_trio(("flute", 60, 84), ("viola", 48, 76), ("bassoon", 36, 58)))
    _assert_compass_overlap(brief=brief, scoring=_trio(("flute", 60, 84), ("violin", 58, 88), ("bassoon", 36, 58)))


def check_a_formation_less_scoring_is_refused() -> None:
    """The adjacency is the formation's, so a scoring carrying none is refused by name, never read by index."""
    bare = replace(_pairing(("violin", 55, 84), ("cello", 36, 74)), formation=None)
    with pytest.raises(AssertionError, match="carries none"):
        _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=bare)


def check_a_body_order_against_part_order_is_refused_naming_t1() -> None:
    """A keyboard whose body order reads bottom to top has no vertical order before T1's home windows."""
    keyboard = a_keyboard_scoring(voice_count=2)
    assert keyboard.formation is not None
    reversed_body = replace(keyboard, formation=with_bodies_reversed(keyboard.formation))
    with pytest.raises(AssertionError, match="T1"):
        _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=reversed_body)
