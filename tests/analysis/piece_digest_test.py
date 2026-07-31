"""End-to-end guards for the single-piece digest, with BWV 855 as the oracle.

The E minor fugue was measured by hand against the DB and written up in
docs/Tier6_Reference/bwv855_analysis.md. Those numbers are the fixture: the digest
must recover them without being told anything about fugues. If a change to the
engine stops it finding the two octave bars or the literal episode repeat, these fail.

Bar numbering here is the digest's own (offset + initial metre), which for this source
runs one ahead of the printed score because the MIDI carries an empty leading bar --
score bar N is digest bar N+1. The write-up uses score bars; the assertions below say
which is which so the two never drift.
"""
from __future__ import annotations

import pytest

from analysis.form.form_windows import bar_length, rebar
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_reader import open_ro
from analysis.io.corpus_provenance import is_canonical_schema
from analysis.piece.piece_digest import digest
from analysis.piece.piece_profile import surface
from analysis.piece.piece_recurrence import recalls
from analysis.piece.piece_texture import crossings, dovetail, doubling

_BWV855_FUGUE = 500       # canonical.db movement id
_SCORE_TO_DIGEST = 1      # the source's empty leading bar


def _rows(path: str) -> list:
    conn = open_ro(path)
    piece = load_movement(conn, _BWV855_FUGUE)
    return rebar(piece.rows, bar_length(piece.header))


def check_canonical_schema_is_detected(canonical_db, bach_db) -> None:
    """The reader is chosen from the DB, not from a flag. Both directions asserted,
    so a detector that always says 'canonical' fails."""
    assert is_canonical_schema(open_ro(canonical_db))
    assert not is_canonical_schema(open_ro(bach_db))


def check_movement_500_is_the_two_stream_fugue(canonical_db) -> None:
    conn = open_ro(canonical_db)
    piece = load_movement(conn, _BWV855_FUGUE)
    assert len(piece.rows) == 811, f"expected 811 notes, got {len(piece.rows)}"
    assert len({r.track for r in piece.rows}) == 2
    assert piece.header["work"] == "BWV 855"
    assert piece.header["timenum"] == "3" and piece.header["timeden"] == "4"


def check_absent_movement_throws_rather_than_returning_nothing(canonical_db) -> None:
    """REJECT fixture: an id with no canonical encoding must be loud. A reader that
    returns an empty piece analyses nothing while reporting success."""
    with pytest.raises(AssertionError, match="no notes"):
        load_movement(open_ro(canonical_db), -1)


def check_the_only_break_in_the_surface_is_the_encoding_artifact(canonical_db) -> None:
    """Read as encoded, the surface is NOT quite unbroken -- and the single gap is
    the stuck velocity-1 note after the final chord, not music. The continuity
    measure and the hygiene check must agree about where the defect is."""
    s = surface(_rows(canonical_db))
    assert abs(s.grid - 0.0625) < 1e-9, f"expected a 16th lattice, got {s.grid}"
    assert s.longest_gap == 6, f"expected one 6-slot gap, got {s.longest_gap}"
    assert abs(s.gap_at - 31.625) < 1e-9, f"gap at {s.gap_at}, not the artifact"


def check_the_music_proper_is_perpetual_motion(canonical_db) -> None:
    """Drop the trailing artifact and the perpetual-motion finding holds exactly:
    every lattice slot from bar 1 to the final chord carries an onset in one voice
    or the other, across all 42 bars."""
    rows = _rows(canonical_db)
    last = max(r.offset for r in rows)          # the stranded note; music ends before it
    s = surface([r for r in rows if r.offset < last])
    assert s.occupancy == 1.0, f"expected an unbroken surface, got {s.occupancy}"
    assert s.longest_gap == 0


def check_no_voice_crossing_anywhere(canonical_db) -> None:
    assert crossings(_rows(canonical_db)) == []


def check_both_octave_passages_are_found(canonical_db) -> None:
    """The two structural seams -- the piece's only punctuation. Score bar 19 doubles
    at TWO octaves, score bar 38 at one."""
    runs = {d.start_bar: d for d in doubling(_rows(canonical_db))}
    first, second = 19 + _SCORE_TO_DIGEST, 38 + _SCORE_TO_DIGEST
    assert first in runs and second in runs, f"found runs at {sorted(runs)}"
    assert runs[first].semitones == 24 and runs[first].slots >= 12
    assert runs[second].semitones == 12 and runs[second].slots >= 12


def check_countersubject_dovetailing_is_present(canonical_db) -> None:
    assert dovetail(_rows(canonical_db)) > 0


def _pairs(found: list, kind: str) -> set:
    return {(r.bar_a - _SCORE_TO_DIGEST, r.bar_b - _SCORE_TO_DIGEST)
            for r in found if r.kind == kind}


def check_recurrence_recovers_the_episode_reuse(canonical_db) -> None:
    """Unprompted, the engine must find both episode relations: Episode IV repeating
    Episode II's bars verbatim nineteen bars later, and Episode III restating Episode
    I with the two voices exchanged."""
    rows = _rows(canonical_db)
    found = recalls(rows, bar_len=bar_length({"timenum": "3", "timeden": "4"}),
                    grid=surface(rows).grid)
    literal = _pairs(found, "literal")
    assert (15, 35) in literal and (16, 36) in literal, sorted(literal)
    exchanged = _pairs(found, "exchanged")
    assert (5, 24) in exchanged, sorted(exchanged)


def check_hygiene_catches_the_stuck_final_note(canonical_db) -> None:
    """The velocity-1 D4 after the final chord: the only quarter in the piece and
    stranded well clear of it. The digest must surface it without knowing about
    velocity at all."""
    text = digest(open_ro(canonical_db), _BWV855_FUGUE)
    assert "HYGIENE" in text and "stranded onset" in text, text[-400:]


def check_digest_renders_every_section(canonical_db) -> None:
    text = digest(open_ro(canonical_db), _BWV855_FUGUE)
    for section in ("SURFACE", "STREAMS", "CURRENCY", "TEXTURE", "LANDMARKS",
                    "RECURRENCE", "HYGIENE"):
        assert section in text, f"{section} missing from the digest"
