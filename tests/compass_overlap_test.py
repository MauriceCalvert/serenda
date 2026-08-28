"""Guard: an interweaving grammar (imitative -- invention / ricercar; the
three-voice sinfonia was excised 2026-06-28) needs its ADJACENT voices'
instrument compass to overlap, else the voices are
pinned into separate octaves and the generator is forced into parallel perfects
(D013). `_assert_compass_overlap` fails fast BEFORE generation with a message that
names the offending pair -- no seed can rescue a compass mismatch. A grammar that
does not interweave (`min_voice_overlap_semitones = 0`) is skipped.

The fixtures it must reject / accept (CLAUDE.md testing rule): oboe over a
contrabass violone (0 st) rejected; violin over cello (19 st) accepted; and a
non-interweaving grammar accepts even the 0-st pairing.
"""
import pytest

from common.testing.dto_builders import a_brief, a_instrument, a_scoring
from driver_pipeline import _assert_compass_overlap
from tests.genre_fixture import a_composable_genre


def _pairing(hi: object, lo: object):
    return a_scoring(assignments={0: hi, 1: lo}, preferences={0: "high", 1: "low"})


def check_imitative_rejects_non_overlapping_compass() -> None:
    # oboe (60-84) over a contrabass violone (26-60): they touch at 60 but share no
    # band -> 0 st overlap -> an invention cannot interweave them.
    scoring = _pairing(
        a_instrument(name="oboe", sounding_low=60, sounding_high=84),
        a_instrument(name="violone", sounding_low=26, sounding_high=60),
    )
    g = a_composable_genre()
    with pytest.raises(AssertionError) as exc:
        _assert_compass_overlap(brief=a_brief(genre=g), scoring=scoring)
    msg: str = str(exc.value)
    assert "compass must overlap" in msg, msg
    assert "oboe" in msg and "violone" in msg, msg
    assert "only overlap by 0 semitones" in msg, msg


def check_imitative_accepts_overlapping_compass() -> None:
    # violin (55-84) over cello (36-74): 19 st overlap -> interweaves fine.
    scoring = _pairing(
        a_instrument(name="violin", sounding_low=55, sounding_high=84),
        a_instrument(name="cello", sounding_low=36, sounding_high=74),
    )
    _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=scoring)  # no raise


def check_borderline_recorder_duo_overlap_passes() -> None:
    # recorder_alto (65-91) over recorder_bass (53-76): 11 st overlap, above the
    # 7-st floor -> viable, must NOT be rejected.
    scoring = _pairing(
        a_instrument(name="recorder_alto", sounding_low=65, sounding_high=91),
        a_instrument(name="recorder_bass", sounding_low=53, sounding_high=76),
    )
    _assert_compass_overlap(brief=a_brief(genre=a_composable_genre()), scoring=scoring)  # no raise


def check_non_interweaving_grammar_skips_the_check() -> None:
    # A grammar with min_voice_overlap_semitones = 0 (periodic: melody +
    # accompaniment, not interweaving) accepts even the 0-overlap pairing.
    scoring = _pairing(
        a_instrument(name="oboe", sounding_low=60, sounding_high=84),
        a_instrument(name="violone", sounding_low=26, sounding_high=60),
    )
    _assert_compass_overlap(
        brief=a_brief(genre=a_composable_genre(), composition_model="periodic"),
        scoring=scoring,
    )  # no raise
