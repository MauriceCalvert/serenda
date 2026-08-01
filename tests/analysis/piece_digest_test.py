"""End-to-end guards for the single-piece digest, with BWV 855 as the oracle.

The E minor fugue was measured by hand against the DB and written up in
docs/Tier6_Reference/bwv855_analysis.md. Those numbers are the fixture: the digest
must recover them without being told anything about fugues. If a change to the
engine stops it finding the two octave bars or the literal episode repeat, these fail.

THE ORACLE IS NAMED, NOT NUMBERED (#0226). This file used to open with
`_BWV855_FUGUE = 500`, a movement row id. The entity-model repoint re-keyed the corpus,
500 stopped being the preferred reading of its (work, ordinal) set, and nine of these
eleven checks went red at their first line -- failing identically for any rebuild, so
they could not self-heal and taught whoever ran the suite that the red was normal. A row
id is not a stable name for a piece of music; `BWV 855, movement 2` is, and the corpus
states it. Replacing 500 with today's id would merely re-arm the trap.

AND ITS BARS ARE RELATIVE, NOT ABSOLUTE (#0238). The same trap has a second half, and
naming the movement did not close it: this file went red again at the very next rebuild
because it pinned ABSOLUTE bar numbers, which the grid anchor is free to move. It has
moved twice. #0225 stamped the grid from the notated origin rather than the first note;
#0242 is open on that origin still absorbing a MIDI count-in bar, and BWV 855's file
carries exactly such a bar -- measured here, the movement's first onset sits at offset
0.75 (one 3/4 bar) and its bars run 2..43 rather than 1..42.

So every bar assertion below is stated as an offset from the movement's OWN first bar,
and every position as a relation between measured quantities. The write-up's "score bar
19" means *the 19th bar of the movement*, and that is what is asserted -- true whether
the anchor puts the movement's first bar at 1 or at 2, and still false if the doubling
run moves to the 20th bar of the music. Fixing #0242 will shift these numbers back by
one and must NOT touch this file; if it does, the assertions were absolute again.

The hand-measured oracle values are unchanged throughout. What changed is that they are
now read as spans and intervals, which is what the write-up actually measured.
"""
from __future__ import annotations

import pytest

from analysis.form.form_windows import bar_length, rebar
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_reader import open_ro
from analysis.io.corpus_provenance import is_canonical_schema
from analysis.io.selection import Slice, select_movements
from analysis.piece.piece_digest import digest
from analysis.piece.piece_profile import surface
from analysis.piece.piece_recurrence import recalls
from analysis.piece.piece_texture import crossings, dovetail, doubling

_CATALOG = "BWV"
_NUMBER = 855
_FUGUE_ORDINAL = 2        # the work is a prelude-and-fugue pair; the fugue is second
_NOTES = 811              # the hand-measured note count, from the write-up
_BARS = 42                # ditto, and the movement now numbers its own bars 1..42


@pytest.fixture
def bwv855_fugue(canonical_db) -> int:
    """The E minor fugue's movement id in THIS corpus, resolved by catalogue.

    The skip here is deliberately distinct from the conftest's "no DB" skip: that one
    means "you are in a worktree", this one means "the corpus is present and does not
    hold the oracle". Collapsing them would turn a corpus that lost BWV 855 into a
    silent pass.
    """
    conn = open_ro(canonical_db)
    held = conn.execute(
        "SELECT COUNT(*) FROM vMovement WHERE catalog = ? AND catalog_number = ? "
        "AND ordinal = ?", (_CATALOG, str(_NUMBER), _FUGUE_ORDINAL)).fetchone()[0]
    if not held:
        pytest.skip(
            f"this corpus holds no {_CATALOG} {_NUMBER} movement {_FUGUE_ORDINAL} "
            f"(the E minor fugue), so the hand-measured oracle has nothing to check "
            f"against. NOT the same as an absent DB -- the corpus is here.")
    chosen = select_movements(conn, Slice(
        name="bwv855_fugue", catalog=_CATALOG, numbers=(_NUMBER,),
        ordinals=(_FUGUE_ORDINAL,)))
    ids = sorted(chosen)
    assert len(ids) == 1, (
        f"{_CATALOG} {_NUMBER} movement {_FUGUE_ORDINAL} resolved to {len(ids)} "
        f"movements ({ids}). vMovement serves one canonical encoding per movement, so "
        f"more than one means the (work, ordinal) key is not unique in this corpus.")
    return ids[0]


def _rows(path: str, movement: int) -> list:
    conn = open_ro(path)
    piece = load_movement(conn, movement)
    return rebar(piece.rows, bar_length(piece.header))


def _first_bar(rows: list) -> int:
    """The movement's own first bar -- the origin every oracle bar below counts from.

    Read, never assumed: the grid anchor decides whether the music starts at bar 1 or
    behind a count-in (#0242), and neither reading changes which bar of the MUSIC the
    write-up measured.
    """
    return min(r.bar for r in rows)


def check_canonical_schema_is_detected(canonical_db, bach_db) -> None:
    """The reader is chosen from the DB, not from a flag. Both directions asserted,
    so a detector that always says 'canonical' fails."""
    assert is_canonical_schema(open_ro(canonical_db))
    assert not is_canonical_schema(open_ro(bach_db))


def check_the_oracle_resolves_to_the_two_stream_fugue(canonical_db, bwv855_fugue) -> None:
    """The catalogue lookup must land on the music the write-up measured, which is what
    makes every check below meaningful. Note count, stream count and metre together
    identify it without reference to any row id."""
    piece = load_movement(open_ro(canonical_db), bwv855_fugue)
    assert len(piece.rows) == _NOTES, f"expected {_NOTES} notes, got {len(piece.rows)}"
    assert len({r.track for r in piece.rows}) == 2
    assert piece.header["work"] == f"{_CATALOG} {_NUMBER}"
    assert piece.header["timenum"] == "3" and piece.header["timeden"] == "4"


def check_a_catalogue_number_the_corpus_lacks_fails_loudly(canonical_db) -> None:
    """REJECT fixture (E007). A lookup the corpus cannot satisfy must THROW, naming the
    filters -- never quietly select some other movement. Without this, the fix to #0226
    would be as unfalsifiable as the pinning it replaced."""
    with pytest.raises(AssertionError, match="no canonical movement matches"):
        select_movements(open_ro(canonical_db), Slice(
            name="absent", catalog=_CATALOG, numbers=(99999,)))


def check_an_ordinal_the_work_lacks_fails_loudly(canonical_db) -> None:
    """The same guard on the other half of the key: a real work, an ordinal it has no
    movement for. A lookup that fell back to 'any movement of BWV 855' would pass the
    check above and silently analyse the prelude."""
    with pytest.raises(AssertionError, match="no canonical movement matches"):
        select_movements(open_ro(canonical_db), Slice(
            name="absent-ordinal", catalog=_CATALOG, numbers=(_NUMBER,),
            ordinals=(99,)))


def check_absent_movement_throws_rather_than_returning_nothing(canonical_db) -> None:
    """REJECT fixture: an id with no canonical encoding must be loud. A reader that
    returns an empty piece analyses nothing while reporting success.

    Matched on the ID, not on one guard's wording. An absent movement now trips the
    grid's missing-ppq refusal before it ever reaches the note load, so pinning the
    old "no notes" text asserted WHICH loud refusal fires first -- a fact about call
    order, not about the contract. The contract is that it refuses and says which
    movement.
    """
    with pytest.raises(AssertionError, match="movement -1"):
        load_movement(open_ro(canonical_db), -1)


def check_the_only_break_in_the_surface_is_the_encoding_artifact(
        canonical_db, bwv855_fugue) -> None:
    """Read as encoded, the surface is NOT quite unbroken -- and the single gap is
    the stuck velocity-1 note after the final chord, not music. The continuity
    measure and the hygiene check must agree about where the defect is."""
    rows = _rows(canonical_db, bwv855_fugue)
    s = surface(rows)
    assert abs(s.grid - 0.0625) < 1e-9, f"expected a 16th lattice, got {s.grid}"
    assert s.longest_gap == 6, f"expected one 6-slot gap, got {s.longest_gap}"
    # The gap's ABSOLUTE offset moves with the grid anchor; what identifies it as the
    # artifact is that it runs right up to the stranded note and nothing follows.
    stranded = max(r.offset for r in rows)
    assert abs(s.gap_at + s.longest_gap * s.grid - stranded) < 1e-9, (
        f"the gap at {s.gap_at} does not end on the stranded onset at {stranded}, "
        f"so it is a hole in the music rather than the encoding artifact")


def check_the_music_proper_is_perpetual_motion(canonical_db, bwv855_fugue) -> None:
    """Drop the trailing artifact and the perpetual-motion finding holds exactly:
    every lattice slot from bar 1 to the final chord carries an onset in one voice
    or the other, across all 42 bars."""
    rows = _rows(canonical_db, bwv855_fugue)
    last = max(r.offset for r in rows)          # the stranded note; music ends before it
    s = surface([r for r in rows if r.offset < last])
    assert s.occupancy == 1.0, f"expected an unbroken surface, got {s.occupancy}"
    assert s.longest_gap == 0
    span = max(r.bar for r in rows) - _first_bar(rows) + 1
    assert span == _BARS, (
        f"the movement spans {span} bars, not the hand-measured {_BARS}")


def check_no_voice_crossing_anywhere(canonical_db, bwv855_fugue) -> None:
    assert crossings(_rows(canonical_db, bwv855_fugue)) == []


def check_both_octave_passages_are_found(canonical_db, bwv855_fugue) -> None:
    """The two structural seams -- the piece's only punctuation. The 19th bar of the
    movement doubles at TWO octaves, the 38th at one."""
    rows = _rows(canonical_db, bwv855_fugue)
    runs = {d.start_bar: d for d in doubling(rows)}
    origin = _first_bar(rows)
    first, second = origin + 18, origin + 37
    assert first in runs and second in runs, (
        f"expected doubling in the 19th and 38th bars of the movement "
        f"(bars {first} and {second} as numbered here); found runs at {sorted(runs)}")
    assert runs[first].semitones == 24 and runs[first].slots >= 12
    assert runs[second].semitones == 12 and runs[second].slots >= 12


def check_countersubject_dovetailing_is_present(canonical_db, bwv855_fugue) -> None:
    assert dovetail(_rows(canonical_db, bwv855_fugue)) > 0


def _pairs(found: list, kind: str) -> set:
    return {(r.bar_a, r.bar_b) for r in found if r.kind == kind}


def check_recurrence_recovers_the_episode_reuse(canonical_db, bwv855_fugue) -> None:
    """Unprompted, the engine must find both episode relations: Episode IV repeating
    Episode II's bars verbatim nineteen bars later, and Episode III restating Episode
    I with the two voices exchanged."""
    rows = _rows(canonical_db, bwv855_fugue)
    found = recalls(rows, bar_len=bar_length({"timenum": "3", "timeden": "4"}),
                    grid=surface(rows).grid)
    origin = _first_bar(rows)
    literal = _pairs(found, "literal")
    assert (origin + 14, origin + 34) in literal, (
        f"the 15th bar of the movement is not recalled literally in the 35th: "
        f"{sorted(literal)}")
    assert (origin + 15, origin + 35) in literal, (
        f"the 16th bar of the movement is not recalled literally in the 36th: "
        f"{sorted(literal)}")
    exchanged = _pairs(found, "exchanged")
    assert (origin + 4, origin + 23) in exchanged, (
        f"the 5th bar of the movement is not restated voice-exchanged in the 24th: "
        f"{sorted(exchanged)}")


def check_hygiene_catches_the_stuck_final_note(canonical_db, bwv855_fugue) -> None:
    """The velocity-1 D4 after the final chord: the only quarter in the piece and
    stranded well clear of it. The digest must surface it without knowing about
    velocity at all."""
    text = digest(open_ro(canonical_db), bwv855_fugue)
    assert "HYGIENE" in text and "stranded onset" in text, text[-400:]


def check_digest_renders_every_section(canonical_db, bwv855_fugue) -> None:
    text = digest(open_ro(canonical_db), bwv855_fugue)
    for section in ("SURFACE", "STREAMS", "CURRENCY", "TEXTURE", "LANDMARKS",
                    "RECURRENCE", "HYGIENE"):
        assert section in text, f"{section} missing from the digest"
