"""Guard: an interweaving grammar (the imitative Form) needs each pair of ADJACENT parts'
instrument compass to overlap, else the parts are
pinned into separate octaves and the generator is forced into parallel perfects
(D013). `_assert_compass_overlap` fails fast BEFORE generation with a message that
names the offending pair -- no seed can rescue a compass mismatch. A grammar that
does not interweave (`min_voice_overlap_semitones = 0`) is skipped. Adjacent = consecutive
in the formation's vertical order, across bodies (`imitative_parts.vertical_order`,
nvoice_parts.md S10.6 item 121; the parts core's K10), so every scoring here carries its
formation, whose bodies are its instruments'.

The fixtures it must reject / accept (CLAUDE.md testing rule): oboe over a
contrabass violone (0 st) rejected; violin over cello (19 st) accepted; and a
non-interweaving grammar accepts even the 0-st pairing. Three players: only ADJACENT
parts are compared (the outer pair may be disjoint), and the adjacent pair that shares no
band is the one named. Refused by name: a scoring with no formation, and a formation whose
body order contradicts its part order (its vertical order is T1's).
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
    return formed(a_scoring(assignments={0: _player(*hi, part=0), 1: _player(*lo, part=1)},
                            preferences={0: "high", 1: "low"}), formation="duo_2")


def _trio(*lines: tuple[str, int, int]) -> Scoring:
    return formed(a_scoring(assignments={i: _player(*line, part=i) for i, line in enumerate(lines)},
                            preferences={0: "high", 1: "mid", 2: "low"}), formation="trio_3")


def check_imitative_rejects_non_overlapping_compass() -> None:
    # oboe (60-84) over a contrabass violone (26-60): they touch at 60 but share no
    # band -> 0 st overlap -> an imitative piece cannot interweave them.
    scoring = _pairing(("oboe", 60, 84), ("violone", 26, 60))
    g = a_composable_genre()
    with pytest.raises(AssertionError) as exc:
        _assert_compass_overlap(brief=a_brief(genre=g), scoring=scoring)
    msg: str = str(exc.value)
    assert "compass must overlap" in msg, msg
    assert "oboe" in msg and "violone" in msg, msg
    assert "only overlap by 0 semitones" in msg, msg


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


def check_three_players_compare_only_adjacent_parts() -> None:
    """The outer pair (60-84 over 36-58) shares no band, but each part overlaps its neighbour in the vertical
    order, so the trio interweaves; move the middle part out of the lower one's band and that pair is named."""
    brief = a_brief(genre=a_composable_genre())
    _assert_compass_overlap(brief=brief, scoring=_trio(("flute", 60, 84), ("viola", 48, 76), ("bassoon", 36, 58)))
    with pytest.raises(AssertionError) as exc:
        _assert_compass_overlap(
            brief=brief, scoring=_trio(("flute", 60, 84), ("violin", 58, 88), ("bassoon", 36, 58)))
    msg: str = str(exc.value)
    assert "violin" in msg and "bassoon" in msg and "flute" not in msg, msg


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
