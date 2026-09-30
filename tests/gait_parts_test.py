"""`gait.gait_parts`: the periodic gait's two PARTS (docs/Tier3_Design/nvoice_parts.md S9.1 S54-S57, S10.6 items
134-136; the parts core's K11).

The MELODY is the formation's first part and the BASS its foundation, each with its instrument (the scoring's row)
and its root-anchor seat target from the gait's seat-target file (`SEAT_TARGETS`) resolved on the piece's formation.
Every seat here is read from the shipped file by owner SELECTOR, never restated (`tests/seat_targets_load_test.py`
pins the numbers) and never through the resolver under test.

Must-pass: the default keyboard; a shipped duo_2 consort, two players on distinct bodies, where a file keyed by part
NAME would refuse (item 134); the gait's below-the-melody frame is `gait_bass`'s unconditional refusal (item 136),
not a pair-class check here. The FOUNDATION read is told apart from the old rank read (the bass = the lowest-seated voice) past the loader (item 67's
method): keyboard_3_rh with its foundation moved onto the MIDDLE part (`tests.formed_scoring.with_foundation`; the
loader refuses it), where a rank read gives part 2 and the foundation is part 1.

Must-reject (E007, one broken rule each): a scoring with no formation; a formation whose first part is its
foundation (the gait sets a melody over a bass, two parts).
"""
import re
from dataclasses import replace

import pytest

from common import voice_layout
from common.constants_formation import PAIR_DISTINCT
from common.constants_texture import OWNER_SELECTOR_FIRST_IN_ORDER, OWNER_SELECTOR_FOUNDATION
from common.domain import Scoring
from common.seat_targets_load import load_seat_target_table
from common.testing.scoring_builders import a_consort_scoring, a_keyboard_scoring
from gait.gait_parts import SEAT_TARGETS, GaitPart, gait_parts
from tests.formed_scoring import with_foundation

# A shipped duo_2 consort (data/consorts/violin_cello.yaml): a violin over a cello, each its own player.
_DUO_CONSORT: str = "violin_cello"
_DUO_FORMATION: str = "duo_2"


def _seat(selector: str) -> int:
    """The gait's seat for owner *selector*, as its shipped file states it."""
    return dict(load_seat_target_table(name=SEAT_TARGETS).targets)[selector]


def _expected(scoring: Scoring, *, melody: int, bass: int) -> tuple[GaitPart, GaitPart]:
    """The (melody, bass) the gait must resolve on *scoring*: parts *melody* and *bass*, each on its own scoring
    row, seated at the file's first-in-order and foundation targets."""
    return (GaitPart(part=melody, instrument=scoring.assignments[melody],
                     seat_midi=_seat(OWNER_SELECTOR_FIRST_IN_ORDER)),
            GaitPart(part=bass, instrument=scoring.assignments[bass], seat_midi=_seat(OWNER_SELECTOR_FOUNDATION)))


def check_the_file_seats_the_melody_and_the_bass_apart() -> None:
    """Fixture guard: the two seats differ, so a melody read at the bass's seat (or the reverse) fails below."""
    assert _seat(OWNER_SELECTOR_FIRST_IN_ORDER) != _seat(OWNER_SELECTOR_FOUNDATION)


def check_the_keyboard_s_melody_is_its_first_part_and_its_bass_its_foundation() -> None:
    scoring = a_keyboard_scoring()
    assert scoring.assignments[0] != scoring.assignments[1], (
        "fixture: the hands' rows must differ, or a swap is invisible")
    assert gait_parts(scoring=scoring) == _expected(scoring, melody=0, bass=1)


def check_a_duo_consort_s_melody_is_its_first_player_and_its_bass_its_foundation() -> None:
    """Two players on distinct bodies resolve, unrefused: the file is keyed by owner selector, not part name."""
    scoring = a_consort_scoring(consort=_DUO_CONSORT)
    assert scoring.formation is not None and scoring.formation.name == _DUO_FORMATION, (
        f"fixture: consort {_DUO_CONSORT!r} must bind formation {_DUO_FORMATION!r}")
    assert scoring.formation.pair_class(0, 1) == PAIR_DISTINCT, "fixture: the duo's two parts are two players"
    assert scoring.assignments[0] != scoring.assignments[1], "fixture: the players' rows must differ"
    assert gait_parts(scoring=scoring) == _expected(scoring, melody=0, bass=1)


def check_the_bass_is_the_foundation_not_the_lowest_seated_part() -> None:
    """keyboard_3_rh with its foundation moved onto the middle part (past the loader): the bass is part 1, on part
    1's row and at the foundation's seat, where a rank read gives part 2."""
    keyboard = a_keyboard_scoring(voice_count=3)
    assert keyboard.formation is not None, "fixture: the keyboard scoring carries its formation"
    moved = replace(keyboard, formation=with_foundation(keyboard.formation, part=1))
    assert moved.formation is not None and moved.formation.foundation() == 1, "fixture did not move the foundation"
    assert voice_layout.from_scoring(scoring=moved).bass == 2, "control: a rank read gives the lowest-seated part"
    assert moved.assignments[1] != moved.assignments[2], "fixture: the two lower rows must differ"
    assert gait_parts(scoring=moved) == _expected(moved, melody=0, bass=1)


def check_a_scoring_with_no_formation_is_refused() -> None:
    """MUST-REJECT: the parts are the formation's, so a formation-less scoring (the default keyboard's rows, its
    formation dropped) is refused by name rather than read by rank."""
    bare = replace(a_keyboard_scoring(), formation=None)
    with pytest.raises(AssertionError, match=re.escape("scoring_from_formation")):
        gait_parts(scoring=bare)


def check_a_formation_whose_first_part_is_its_foundation_is_refused() -> None:
    """MUST-REJECT: keyboard_2 with its foundation moved onto its first part (past the loader), so the melody and
    the bass would be one part. The gait's own refusal, not the seat file's (whose two selectors would also
    disagree on part 0): it names the formation."""
    keyboard = a_keyboard_scoring()
    assert keyboard.formation is not None, "fixture: the keyboard scoring carries its formation"
    first_is_foundation = replace(keyboard, formation=with_foundation(keyboard.formation, part=0))
    assert first_is_foundation.formation is not None
    assert first_is_foundation.formation.first_in_order() == first_is_foundation.formation.foundation() == 0, (
        "fixture did not move the foundation onto the first part")
    with pytest.raises(AssertionError, match=r"(?i)melody over a bass") as refused:
        gait_parts(scoring=first_is_foundation)
    message: str = str(refused.value)
    assert "two parts" in message and first_is_foundation.formation.name in message, message
