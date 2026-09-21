"""Falsifiable checks for canonical movement selection (E007, spec S13).

The six legacy work-sets died because two of them pinned RAW PIECE IDS into bach.db, and
ids do not survive a rebuild (S13). So the property that matters here is not "the filter
filters" but "selection is addressed by CATALOGUE, and an empty result is an error rather
than a silently successful analysis of nothing".

The dedup tiebreak the legacy work-sets carried is deliberately absent: `vMovement`
exposes one canonical encoding per movement already. `check_no_duplicate_encodings`
asserts that absence is safe rather than assumed.

The GENRE checks below guard a second property, and it is a property about honesty
rather than filtering: a genre slice can only find what the catalogue labelled, so it
must announce that it is a lower bound, must reject a genre the corpus does not carry
(naming what it does), and must NOT cry lower-bound on a slice that named no genre or on
a corpus that labels everything -- a warning that fires always is a warning nobody reads.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from analysis.io.corpus_reader import open_ro
from analysis.io.selection import (DEFAULT_DB, Slice, coverage_note, genre_coverage,
                                   genre_vocabulary, select_movements)

# (ID, work, catalog, catalog_number, ordinal, genre, work_genre, actuators).
# Deliberately UNEVEN: two of the five movements carry no genre, which is the corpus's
# real shape (189 of 1,322) and the condition every lower-bound check below depends on.
# The actuator counts mirror the other real unevenness -- movement 10 is the six-actuator
# ORGAN prelude among the two-hand ones, which is what `--max-actuators` exists to cut.
# Movement 14 is the other end of the corpus: a SOLO CELLO prelude, catalogued `Vc`, of
# exactly the texture `--max-actuators` waves through and `voice_roles` never refused
# (#0523).
_ROWS = ((10, 1, "BWV", 846, 1, "prelude", "prelude-and-fugue", 6),
         (11, 1, "BWV", 846, 2, "", "prelude-and-fugue", 2),
         (12, 2, "BWV", 847, 1, "allemande", "suite", 3),
         (13, 3, "TWV", 33, 1, "", "", 4),
         (14, 4, "BWV", 1007, 1, "prelude", "suite", 2))
# (ID, scoring) for the works the movements above belong to.
_WORKS = ((1, "Keyboard"), (2, "Keyboard"), (3, "Keyboard"), (4, "Vc"), (5, "Vl"))


def _corpus(path: Path, rows: tuple[tuple, ...] = _ROWS,
            works: tuple[tuple, ...] = _WORKS) -> str:
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, work INT, catalog TEXT, "
                 "catalog_number INT, ordinal INT, genre TEXT, work_genre TEXT, "
                 "actuators INT)")
    conn.execute("CREATE TABLE tWork (ID INTEGER PRIMARY KEY, scoring TEXT)")
    conn.executemany("INSERT INTO tMovement VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    conn.executemany("INSERT INTO tWork VALUES (?, ?)", works)
    conn.execute("CREATE VIEW vMovement AS SELECT * FROM tMovement")
    conn.commit()
    conn.close()
    return str(path)


def _genreless_corpus(path: Path) -> str:
    """A corpus whose vMovement predates the genre columns -- a legacy composer DB."""
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, catalog TEXT, "
                 "catalog_number INT, ordinal INT)")
    conn.execute("INSERT INTO tMovement VALUES (10, 'BWV', 846, 1)")
    conn.execute("CREATE VIEW vMovement AS SELECT * FROM tMovement")
    conn.commit()
    conn.close()
    return str(path)


def check_default_db_is_canonical() -> None:
    """The default corpus must be the LIVE one. bach.db is retired read-only and its ids
    are dead, so defaulting there would hand every tool a corpus it may not regenerate."""
    assert DEFAULT_DB == "canonical.db"


def check_empty_slice_takes_everything(tmp_path: Path) -> None:
    """No filter means the whole canonical corpus, in catalogue order."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="all"))) == [10, 11, 12, 13]


def check_catalogue_filter_selects_by_name_not_id(tmp_path: Path) -> None:
    """Selection addresses the catalogue, which survives a rebuild; raw ids do not."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="bwv", catalog="BWV"))
    assert list(got) == [10, 11, 12], got


def check_number_and_ordinal_narrow_together(tmp_path: Path) -> None:
    """A work's single movement: catalogue + number + ordinal, ANDed."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="p1", catalog="BWV", numbers=(846,),
                                       ordinals=(1,)))
    assert list(got) == [10], got


def check_index_maps_to_itself(tmp_path: Path) -> None:
    """The `{index -> id}` shape the work-set API returned is preserved, so consumers
    that index by a stable key keep working."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert select_movements(conn, Slice(name="x", catalog="TWV")) == {13: 13}


def check_limit_caps_after_ordering(tmp_path: Path) -> None:
    """A smoke-run cap must be deterministic, so it applies AFTER the catalogue order."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="two", limit=2))) == [10, 11]


def check_empty_result_is_rejected(tmp_path: Path) -> None:
    """REJECT: a slice matching nothing. This is the bach_concerto 7->0 failure mode --
    it must fail rather than analyse nothing and report success."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError) as e:
        select_movements(conn, Slice(name="nope", catalog="HWV"))
    assert "no canonical movement matches" in str(e.value), str(e.value)


def check_misspelt_catalogue_is_rejected(tmp_path: Path) -> None:
    """REJECT: the realistic typo. `bwv` is not `BWV`, and silently returning nothing
    would look identical to a corpus that genuinely lacks the works."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="catalogue spelling"):
        select_movements(conn, Slice(name="typo", catalog="bwv"))


def check_negative_limit_is_rejected(tmp_path: Path) -> None:
    """REJECT: a negative cap. Python would slice from the END and quietly analyse the
    wrong movements."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="limit must be"):
        select_movements(conn, Slice(name="bad", limit=-1))


def check_max_actuators_cuts_the_wrong_texture(tmp_path: Path) -> None:
    """The texture bound: `voice_roles` is fixed at `keyboard_2hand`, so a six-actuator
    organ movement is not a coarser read but a wrong one. Movement 10 goes."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="kbd", max_actuators=4))
    assert list(got) == [11, 12, 13], got


def check_max_actuators_is_a_filter_not_a_cap(tmp_path: Path) -> None:
    """REJECT the confusion with `limit`: it selects on what the corpus STATES, so it
    keeps every movement under the bound rather than the first N of them."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="two", max_actuators=2))) == [11]
    assert list(select_movements(conn, Slice(name="six", max_actuators=6))) == [10, 11,
                                                                               12, 13]


def check_max_actuators_ands_with_genre(tmp_path: Path) -> None:
    """REJECT: a texture bound that replaced the genre filter instead of narrowing it.
    The only `prelude` in the fixture is the six-actuator one, so the pair matches
    nothing -- and that must throw, not report an empty family."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError) as e:
        select_movements(conn, Slice(name="p", genre="prelude", max_actuators=4))
    assert "max_actuators=4" in str(e.value), str(e.value)


def check_negative_max_actuators_is_rejected(tmp_path: Path) -> None:
    """REJECT: a negative bound. It matches nothing, and the generic empty-slice message
    would send the reader hunting the catalogue spelling instead of their own typo."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="max_actuators must be"):
        select_movements(conn, Slice(name="bad", max_actuators=-1))


def check_movement_genre_selects_the_family(tmp_path: Path) -> None:
    """The move this module exists for: "the allemandes" is a slice, not a hand-listed
    set of numbers and ordinals."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="alle", genre="allemande"))) == [12]


def check_work_genre_is_a_different_question(tmp_path: Path) -> None:
    """The WORK's genre selects every movement of it -- including the movements that
    carry no movement genre of their own. Conflating the two levels would silently drop
    those."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="pf", work_genre="prelude-and-fugue"))
    assert list(got) == [10, 11], got


def check_genre_filters_and_with_the_catalogue(tmp_path: Path) -> None:
    """Genre narrows alongside the other filters rather than replacing them."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="both", catalog="BWV", genre="prelude"))
    assert list(got) == [10], got


def check_genre_case_is_the_callers_typing(tmp_path: Path) -> None:
    """`Allemande` is the same genre as `allemande`; case is how the operator typed it,
    not a different family. It resolves to the catalogue's own spelling."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="c", genre=" Allemande "))) == [12]


def check_unknown_genre_is_rejected_naming_the_vocabulary(tmp_path: Path) -> None:
    """REJECT: a genre the corpus does not carry. `menuet` is spelt `menuet`, and a
    caller who typed `minuet` must be told what exists -- returning nothing would look
    exactly like a corpus that holds no menuets."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError) as e:
        select_movements(conn, Slice(name="typo", genre="minuet"))
    assert "not a genre this corpus carries" in str(e.value), str(e.value)
    assert "allemande" in str(e.value), "the vocabulary must be IN the message"


def check_unknown_work_genre_is_rejected(tmp_path: Path) -> None:
    """REJECT: the same guard on the other level. A work genre resolves against the work
    vocabulary, so a movement genre offered to `--work-genre` is a typo, not a hit."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="not a genre this corpus carries"):
        select_movements(conn, Slice(name="x", work_genre="allemande"))


def check_genre_on_a_legacy_corpus_is_rejected(tmp_path: Path) -> None:
    """REJECT: a corpus with no genre columns at all. `no such column` from sqlite names
    the symptom; the analysis layer must name the cause and the fix."""
    conn = open_ro(_genreless_corpus(tmp_path / "legacy.db"))
    with pytest.raises(AssertionError) as e:
        select_movements(conn, Slice(name="legacy", genre="allemande"))
    assert "cannot be addressed by genre" in str(e.value), str(e.value)


def check_vocabulary_is_read_from_the_corpus(tmp_path: Path) -> None:
    """The addressable vocabulary is the corpus's, in catalogue spelling and sorted --
    never a list hardcoded in the module, which would go stale against the catalogue."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert genre_vocabulary(conn, "genre") == ("allemande", "prelude")
    assert genre_vocabulary(conn, "work_genre") == ("prelude-and-fugue", "suite")


def check_coverage_counts_the_movements_without_a_genre(tmp_path: Path) -> None:
    """Three of the five fixture movements carry a genre; a blank is NOT a genre."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert genre_coverage(conn, "genre") == (3, 5)
    assert genre_coverage(conn, "work_genre") == (4, 5)


def check_a_genre_slice_announces_its_lower_bound(tmp_path: Path) -> None:
    """The honesty gate: a genre slice over a thin catalogue must SAY it is a lower
    bound. Without this, `--genre prelude` -> 15 reads as "Bach wrote 15 preludes"."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    note = coverage_note(conn, Slice(name="p", genre="prelude"))
    assert "LOWER BOUND" in note, note
    assert "2 of 5 movements carry no genre" in note, note


def check_an_ungenred_slice_claims_no_bound(tmp_path: Path) -> None:
    """REJECT the inverse noise: a slice that names no genre is not a lower bound, and
    a warning on every ordinary run would train the reader to ignore it."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert coverage_note(conn, Slice(name="all")) == ""
    assert coverage_note(conn, Slice(name="c", catalog="BWV")) == ""


def check_full_coverage_claims_no_bound(tmp_path: Path) -> None:
    """REJECT: the bound is a statement about MISSING data, so a corpus that labels every
    movement must not carry one."""
    rows = ((10, 1, "BWV", 846, 1, "prelude", "suite", 2),
            (11, 1, "BWV", 846, 2, "gigue", "suite", 2))
    conn = open_ro(_corpus(tmp_path / "full.db", rows))
    assert coverage_note(conn, Slice(name="p", genre="prelude")) == ""


def check_no_duplicate_encodings(tmp_path: Path) -> None:
    """The deleted tiebreak's precondition, asserted rather than assumed: vMovement holds
    ONE row per (catalog, number, ordinal). If a future corpus broke that, selection would
    silently return two encodings of one movement and the dedup would be needed again."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    chosen = select_movements(conn, Slice(name="all"))
    keys = conn.execute("SELECT catalog, catalog_number, ordinal FROM vMovement "
                        "WHERE ID IN (%s)" % ",".join(str(i) for i in chosen)).fetchall()
    assert len(set(keys)) == len(chosen), f"duplicate movement keys in selection: {keys}"


def check_solo_string_source_is_refused(tmp_path: Path) -> None:
    """The #0523 ruling, at the descriptor: a `Vc` work is not a keyboard source, so it
    is out of every slice that does not ask for it -- including one naming the genre it
    shares with the keyboard preludes. Here it is the only survivor of the actuator
    bound, so the slice empties and empty is an ERROR whose message names the filter."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="admit_solo_string=False"):
        select_movements(conn, Slice(name="preludes", genre="prelude", max_actuators=4))


def check_solo_string_refusal_leaves_the_keyboard_preludes(tmp_path: Path) -> None:
    """It refuses the SOURCE, not the genre: the keyboard prelude stays, the cello one
    goes. Movement 10 is out on actuators, 14 on scoring."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="p", genre="prelude"))) == [10]


def check_solo_string_is_admitted_when_the_slice_says_so(tmp_path: Path) -> None:
    """A census that reads pitches rather than hands says so and gets the whole corpus
    back -- the exclusion is a stated property of the slice, never a hidden filter."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="p", genre="prelude",
                                       admit_solo_string=True))
    assert list(got) == [10, 14], got


def check_solo_string_exclusion_is_not_a_catalogue_number_list(tmp_path: Path) -> None:
    """It reads the catalogue's SCORING, so a work the corpus scores `Vc` under any
    number is refused and a keyboard work numbered beside it is not."""
    rows = ((20, 4, "BWV", 500, 1, "prelude", "suite", 2),
            (21, 1, "BWV", 501, 1, "prelude", "suite", 2))
    conn = open_ro(_corpus(tmp_path / "odd.db", rows=rows))
    assert list(select_movements(conn, Slice(name="p", genre="prelude"))) == [21]


def check_corpus_that_cannot_state_scoring_is_rejected(tmp_path: Path) -> None:
    """REJECT: a corpus with no `tWork.scoring`. Admitting solo strings because the
    question could not be asked is exactly the silent drift #0523 is about."""
    path = tmp_path / "legacy.db"
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, work INT, catalog TEXT, "
                 "catalog_number INT, ordinal INT, genre TEXT, work_genre TEXT, "
                 "actuators INT)")
    conn.execute("INSERT INTO tMovement VALUES (10, 1, 'BWV', 846, 1, 'prelude', '', 2)")
    conn.execute("CREATE VIEW vMovement AS SELECT * FROM tMovement")
    conn.commit()
    conn.close()
    with pytest.raises(AssertionError, match="no 'scoring' column"):
        select_movements(open_ro(str(path)), Slice(name="legacy"))


def check_respelt_scoring_is_rejected(tmp_path: Path) -> None:
    """REJECT: a corpus that states no `Vl` work at all. Either the catalogue re-spelled
    the scoring -- in which case the solo strings are silently back in -- or the corpus
    holds none and the slice must SAY it admits them. Both need a human, not a pass."""
    conn = open_ro(_corpus(tmp_path / "respelt.db",
                           works=((1, "Keyboard"), (2, "Keyboard"), (3, "Keyboard"),
                                  (4, "violoncello"), (5, "violin"))))
    with pytest.raises(AssertionError, match="re-spelled a scoring"):
        select_movements(conn, Slice(name="p", genre="prelude"))
