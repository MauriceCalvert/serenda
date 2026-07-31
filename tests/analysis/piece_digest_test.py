"""End-to-end guards for the single-piece digest, with BWV 855 as the oracle.

The E minor fugue was measured by hand against the DB and written up in
docs/Tier6_Reference/bwv855_analysis.md. Those numbers are the fixture: the digest
must recover them without being told anything about fugues. If a change to the
engine stops it finding the two octave bars or the literal episode repeat, these fail.

Bar numbering here is the digest's own (offset + initial metre) and it now AGREES with
the printed score. It used to run one ahead: the MIDI file carries an empty leading bar,
so score bar N was digest bar N+1 and every assertion below carried a `+1`. The entity
model numbers bars from the MOVEMENT's start (E2), and this movement's first onset is
`rawOffset` 0.0 -- no anacrusis, no leading rest -- so the file's empty bar is no longer
in front of it. Measured 2026-07-31: the two octave passages, the episode recurrences and
the surface gap all moved by exactly one bar (0.75 whole notes at 3/4), which is that
leading bar and nothing else. The hand-measured oracle values are UNCHANGED; only the
compensation is gone, so it is not applied here at all.

THE ORACLE IS NAMED, NOT NUMBERED (#0226). This file used to open with
`_BWV855_FUGUE = 500`, a movement row id. The entity-model repoint re-keyed the corpus,
500 stopped being the preferred reading of its (work, ordinal) set, and nine of these
eleven checks went red at their first line -- failing identically for any rebuild, so
they could not self-heal and taught whoever ran the suite that the red was normal. A row
id is not a stable name for a piece of music; `BWV 855, movement 2` is, and the corpus
states it. Replacing 500 with today's id would merely re-arm the trap.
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
    returns an empty piece analyses nothing while reporting success."""
    with pytest.raises(AssertionError, match="no notes"):
        load_movement(open_ro(canonical_db), -1)


def check_the_only_break_in_the_surface_is_the_encoding_artifact(
        canonical_db, bwv855_fugue) -> None:
    """Read as encoded, the surface is NOT quite unbroken -- and the single gap is
    the stuck velocity-1 note after the final chord, not music. The continuity
    measure and the hygiene check must agree about where the defect is."""
    s = surface(_rows(canonical_db, bwv855_fugue))
    assert abs(s.grid - 0.0625) < 1e-9, f"expected a 16th lattice, got {s.grid}"
    assert s.longest_gap == 6, f"expected one 6-slot gap, got {s.longest_gap}"
    assert abs(s.gap_at - 30.875) < 1e-9, f"gap at {s.gap_at}, not the artifact"


def check_the_music_proper_is_perpetual_motion(canonical_db, bwv855_fugue) -> None:
    """Drop the trailing artifact and the perpetual-motion finding holds exactly:
    every lattice slot from bar 1 to the final chord carries an onset in one voice
    or the other, across all 42 bars."""
    rows = _rows(canonical_db, bwv855_fugue)
    last = max(r.offset for r in rows)          # the stranded note; music ends before it
    s = surface([r for r in rows if r.offset < last])
    assert s.occupancy == 1.0, f"expected an unbroken surface, got {s.occupancy}"
    assert s.longest_gap == 0
    assert max(r.bar for r in rows) == _BARS, "the movement numbers its own bars (E2)"


def check_no_voice_crossing_anywhere(canonical_db, bwv855_fugue) -> None:
    assert crossings(_rows(canonical_db, bwv855_fugue)) == []


def check_both_octave_passages_are_found(canonical_db, bwv855_fugue) -> None:
    """The two structural seams -- the piece's only punctuation. Score bar 19 doubles
    at TWO octaves, score bar 38 at one."""
    runs = {d.start_bar: d for d in doubling(_rows(canonical_db, bwv855_fugue))}
    first, second = 19, 38
    assert first in runs and second in runs, f"found runs at {sorted(runs)}"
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
    literal = _pairs(found, "literal")
    assert (15, 35) in literal and (16, 36) in literal, sorted(literal)
    exchanged = _pairs(found, "exchanged")
    assert (5, 24) in exchanged, sorted(exchanged)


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
