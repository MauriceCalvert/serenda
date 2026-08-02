"""Invariant 15's four reject fixtures, in both directions (E007/E008, findings 0253/0254).

This invariant exists BECAUSE certify was green with everything it now catches, so a
battery that only showed it passing would repeat the original mistake. Each check builds
the fault it names on the constraint-stripped fixture corpus and asserts the gate fires;
each is paired with the negative that stops the check degenerating into "more than one
movement is an error".

The fixture corpus holds ONE movement, so every fault below is planted by inserting a
second one. That is the honest shape: the faults are all about a work holding a movement
it should not, or holding one at the wrong scale.
"""
from __future__ import annotations

from certify_reject_fixture import _broken, _run

_IDENTITY = 15

# A second movement of the same work at ordinal 2, with its own actuator. The note it is
# given is what each check varies -- identical to movement 1's, a fraction of it, or fine.
_SECOND_MOVEMENT = (
    "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, title_authority,"
    " genre, time_num, time_den, metre_authority, key_authority, preferred,"
    " preference_reason, derivation) VALUES (2, 1, 2, 'filename', 'Second', 'filename',"
    " '', 4, 4, 'midi', 'none', 1, 'only_file', 1)")
_SECOND_ACTUATOR = ("INSERT INTO tActuator (ID, movement, ordinal, derivation) "
                    "VALUES (3, 2, 1, 1)")


def _note(note_id: int, actuator: int, *, tick: int, midi: int) -> str:
    return ("INSERT INTO tNote (ID, actuator, midiNote, velocity, onset_tick, "
            "release_tick, rawOffset, Offset, Duration, bar, beat, durationDoubt, "
            f"quantise_stamp, derivation) VALUES ({note_id}, {actuator}, {midi}, 64, "
            f"{tick}, {tick + 480}, 0.0, 0.0, 0.25, 1, 1.0, 0, 1, 1)")


def check_15a_rejects_one_piece_of_music_preferred_at_two_ordinals(tmp_path) -> None:
    """BWV 1080's Contrapunctus 11 under two numbering schemes, and BWV 1033's whole
    sonata admitted a second time as its own fifth movement: the work's statistics then
    count that music twice and nothing downstream can notice, because both readings are
    internally consistent.

    The fixture's movement 1 holds two notes at tick 0, pitches 60 and 60 (one per
    actuator); the planted movement 2 is given the same pair, so the note STREAMS are
    identical and the digests collide.
    """
    result = _run(tmp_path, _SECOND_MOVEMENT, _SECOND_ACTUATOR,
                  _note(3, 3, tick=0, midi=60), _note(4, 3, tick=0, midi=60))
    assert _broken(result, _IDENTITY)


def check_15a_stays_silent_on_two_movements_of_the_same_size(tmp_path) -> None:
    """THE DISCRIMINATING NEGATIVE, and it is not hypothetical: BWV 142's arias 'Jesu, dir
    sei Dank' and 'Jesu, dir sei Preis' both hold 1,876 notes over ticks 0..15,168 and are
    different music. #0253 sketches this check as note count AND first/last onset, which
    names those two; the implementation compares the note STREAM, which does not.
    """
    result = _run(tmp_path, _SECOND_MOVEMENT, _SECOND_ACTUATOR,
                  _note(3, 3, tick=0, midi=64), _note(4, 3, tick=0, midi=67))
    assert not _broken(result, _IDENTITY)


def check_15b_rejects_a_fragment_preferred_over_its_sibling(tmp_path) -> None:
    """BWV 995's five-note 'Prelude' preferred over a 1,690-note one, and the Goldberg
    Aria's thirty-two notes of a canon from BWV 1087 preferred over 2,108 notes of the
    Aria. Two candidates at ONE ordinal: the fixture's movement 1 (2 notes) stays
    preferred while a 300-note sibling at the same ordinal is rejected -- 0.67%, under the
    1% floor `PREFERRED_SHARE_MIN` names."""
    sibling = (
        "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
        "title_authority, genre, time_num, time_den, metre_authority, key_authority, "
        "preferred, derivation) VALUES (2, 1, 1, 'filename', 'Big', 'filename', '', 4, 4,"
        " 'midi', 'none', 0, 1)")
    notes = [_note(10 + i, 3, tick=480 * i, midi=60) for i in range(300)]
    result = _run(tmp_path, sibling, _SECOND_ACTUATOR, *notes)
    assert _broken(result, _IDENTITY)


def check_15b_stays_silent_where_the_rejected_sibling_is_comparable(tmp_path) -> None:
    """MUST NOT REJECT: two readings of one movement differing by a written-out repeat is
    the case SPEC section 14 protects, and a gate that failed on it would forbid the
    corpus's ordinary condition. Two notes preferred against three rejected."""
    sibling = (
        "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
        "title_authority, genre, time_num, time_den, metre_authority, key_authority, "
        "preferred, derivation) VALUES (2, 1, 1, 'filename', 'Big', 'filename', '', 4, 4,"
        " 'midi', 'none', 0, 1)")
    notes = [_note(10 + i, 3, tick=480 * i, midi=60) for i in range(3)]
    result = _run(tmp_path, sibling, _SECOND_ACTUATOR, *notes)
    assert not _broken(result, _IDENTITY)


def check_15c_rejects_an_email_address_as_a_movement_title(tmp_path) -> None:
    """BWV 537/5 'email - hotjuggle@hotmail.com' (3,471 notes, the whole Fantasia and
    Fugue in one window) and six rows titled 'dalmojr@magiclink.com.br'. A MIDI text event
    carrying a transcriber's address was read as a movement label, then as a movement."""
    result = _run(tmp_path,
                  "UPDATE tMovement SET title = 'dalmojr@magiclink.com.br' WHERE ID = 1")
    assert _broken(result, _IDENTITY)


def check_15c_stays_silent_on_a_title_holding_an_at_sign(tmp_path) -> None:
    """MUST NOT REJECT: the pattern is `\\S+@\\S+\\.\\S+`, so a title merely containing an
    '@' is not an address. A checker that banned the character would reject real headings."""
    result = _run(tmp_path, "UPDATE tMovement SET title = 'Aria @ 4 voci' WHERE ID = 1")
    assert not _broken(result, _IDENTITY)


def check_15d_rejects_a_file_out_splitting_its_enumerated_work(tmp_path) -> None:
    """BWV 995: eight marker windows for a six-movement suite, windows 1 and 2 capturing 5
    and 4 notes while the music slid into windows 7 and 8. The fixture catalogue names two
    movements of BWV 781, so THREE marker windows over-split it."""
    windows = [
        ("INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
         "title_authority, genre, time_num, time_den, metre_authority, key_authority, "
         f"preferred, derivation) VALUES ({10 + i}, 1, {i + 2}, 'midi_marker', 'W', "
         "'filename', '', 4, 4, 'midi', 'none', 0, 1)") for i in range(3)]
    result = _run(tmp_path,
                  "UPDATE tMovement SET ordinal_authority = 'midi_marker' WHERE ID = 1",
                  *windows)
    assert _broken(result, _IDENTITY)


def check_15d_stays_silent_at_the_attested_count(tmp_path) -> None:
    """MUST NOT REJECT at the boundary: two marker windows against the two movements the
    fixture catalogue names. The check is `windows > named`, not `windows != named` -- a
    file that splits into FEWER windows than the work has movements is an encoding that
    holds part of the work, which is legal and common (E11)."""
    second = (
        "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
        "title_authority, genre, time_num, time_den, metre_authority, key_authority, "
        "preferred, derivation) VALUES (2, 1, 2, 'midi_marker', 'W', 'filename', '', 4, "
        "4, 'midi', 'none', 0, 1)")
    result = _run(tmp_path,
                  "UPDATE tMovement SET ordinal_authority = 'midi_marker' WHERE ID = 1",
                  second)
    assert not _broken(result, _IDENTITY)
