"""Guards for the unbarred-movement refusal (#0227).

116 canonical movements carry NULL bar/beat for EVERY note, because `quantise_rebar`
withholds a metre it cannot determine rather than defaulting to 4/4. Before this, the
reader coerced `int(None)` and died with a bare `TypeError` naming neither the movement,
the cause, nor the fix.

The fixture is SYNTHETIC and hermetic -- a two-movement canonical schema built in memory,
one movement barred and one not -- so it runs in a worktree, where the corpus DBs are
absent. It also pins the DESIGNED state rather than whatever the installed corpus happens
to hold today: a rebuild that barred all 116 must not silently turn these green.

The REJECT half is `check_the_reader_refuses_rather_than_raising_typeerror`: it fails
against the old coercion (which raised TypeError, not AssertionError) and passes after.
"""
from __future__ import annotations

import sqlite3

import pytest

from analysis.io.barring import (Barring, assert_barrable, barring_note, is_barrable,
                                 metre_authority, partition_barrable)
from analysis.io.canonical_reader import load_movement
from tests.analysis.analysis_slice_fixture import MovementSpec, build

_BARRED = 1        # a usable metre map: every note carries a bar
_UNBARRED = 2      # metre_authority 'none' -- the source stated no time signature


def _corpus() -> sqlite3.Connection:
    """A canonical schema holding exactly one barred and one unbarred movement."""
    return build(
        MovementSpec(movement=_BARRED),
        MovementSpec(movement=_UNBARRED, metre_authority="none", time_num=None,
                     time_den=None, barred=False))


def check_the_barred_movement_is_barrable_and_the_other_is_not() -> None:
    """Both directions, so a predicate that always says 'barrable' fails."""
    conn = _corpus()
    assert is_barrable(conn, _BARRED)
    assert not is_barrable(conn, _UNBARRED)


def check_metre_authority_is_read_from_the_corpus() -> None:
    conn = _corpus()
    assert metre_authority(conn, _BARRED) == "midi"
    assert metre_authority(conn, _UNBARRED) == "none"


def check_assert_barrable_passes_the_barred_movement() -> None:
    assert_barrable(_corpus(), _BARRED)


def check_assert_barrable_names_the_cause_and_the_fix() -> None:
    """The diagnosis must name the movement, WHY the corpus declined, and where the
    fix lives -- the three things the bare TypeError did not say."""
    with pytest.raises(AssertionError) as caught:
        assert_barrable(_corpus(), _UNBARRED)
    message = str(caught.value)
    assert f"movement {_UNBARRED}" in message, message
    assert "states no time signature at all" in message, message
    assert "bach_catalogue.yaml" in message, message


def check_a_stated_but_unusable_metre_reports_the_other_cause() -> None:
    """`metre_authority` distinguishes 'no signature' from 'signature, unusable map'.
    They have different fixes, so the message must not collapse them."""
    conn = _corpus()
    conn.execute("UPDATE tMovement SET metre_authority = 'midi' WHERE ID = ?",
                 (_UNBARRED,))
    with pytest.raises(AssertionError, match="unusable"):
        assert_barrable(conn, _UNBARRED)


def check_the_reader_refuses_rather_than_raising_typeerror() -> None:
    """REJECT fixture. Against the pre-fix coercion this raised TypeError from
    `int(bar)`, so it FAILED; it passes only once the reader refuses deliberately."""
    with pytest.raises(AssertionError, match="could not bar it"):
        load_movement(_corpus(), _UNBARRED)


def check_the_reader_still_loads_a_barred_movement() -> None:
    """The refusal must not cost the barrable case anything."""
    piece = load_movement(_corpus(), _BARRED)
    assert len(piece.rows) == 2
    assert [row.bar for row in piece.rows] == [1, 1]


def check_partition_splits_a_mixed_slice_preserving_order() -> None:
    conn = _corpus()
    split = partition_barrable(conn, (_UNBARRED, _BARRED))
    assert split.barrable == (_BARRED,)
    assert split.unbarred == (_UNBARRED,)


def check_partition_of_an_all_barrable_slice_loses_nothing() -> None:
    split = partition_barrable(_corpus(), (_BARRED,))
    assert split == Barring(barrable=(_BARRED,), unbarred=())


def check_the_note_states_the_loss_and_is_silent_when_there_is_none() -> None:
    """A run record must carry the exclusion; a slice that lost nothing must not
    carry a sentence saying so, or the honest case becomes noise."""
    lost = barring_note(Barring(barrable=(1, 2), unbarred=(3,)), slice_name="allemande")
    assert "analyses 2 of 3 movements" in lost, lost
    assert "'allemande'" in lost, lost
    assert barring_note(Barring(barrable=(1,), unbarred=()), slice_name="x") == ""
