"""Invariant 13 (+ its invariant-11 field rules) -- one reject fixture per clause.

Certify is the build's mandatory final gate, and until invariant 13 existed it green-lit
2.1M decoration rows it had never read. Each check below tampers with a DECORATED valid
corpus until one clause fails, then asserts certify names invariant 13 and says why. A
validator that has never failed proves nothing (E007), and a gate over a layer is worth
exactly the rejects it can demonstrate.

The accept pair is the other half: a decorated corpus certifies GREEN with the layer's
counts visible, and an UNDECORATED one also certifies green -- reporting the layer absent
rather than failing, because the pass is separately invocable and a corpus before it is a
real state (`build_canonical.cmd` is fail-fast, so the chain cannot skip it).
"""
from __future__ import annotations

from certify_fixture import build_decorated, build_valid, empty_exclusions
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_decorate import DECORATE_VERSION
from corpus.tools.canonical.certify_decoration import _PER_MOVEMENT, _SPARSE
from corpus.tools.canonical.decorate_schema import DECO_TABLES


def _run(tmp_path, conn, db_path, sources):
    conn.commit()
    conn.close()
    return certify(db_path=db_path, sources_dir=sources,
                   exclusions_path=empty_exclusions(tmp_path))


def _rejects(tmp_path, statements: tuple[str, ...], *, phrase: str,
             work_key: str | None = "G major") -> None:
    """Tamper, certify, and assert invariant 13 names the defect."""
    conn, db_path, sources = build_decorated(tmp_path, work_key=work_key)
    for statement in statements:
        conn.execute(statement)
    result = _run(tmp_path, conn, db_path, sources)
    thirteen = [v for v in result.violations if v.invariant == 13]
    assert thirteen, ("invariant 13 stayed silent; violations were "
                      + str([(v.invariant, v.message) for v in result.violations]))
    assert any(phrase in v.message for v in thirteen), [v.message for v in thirteen]


# --- accept ------------------------------------------------------------------------

def check_a_decorated_corpus_certifies_green(tmp_path) -> None:
    conn, db_path, sources = build_decorated(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]


def check_the_report_shows_the_layer_and_its_withholdings(tmp_path) -> None:
    """S11: the report is gated too. A layer whose presence, row counts and withheld
    sub-layers are not visible is a layer nobody can tell ran."""
    conn, db_path, sources = build_decorated(tmp_path, work_key=None)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]
    text = "\n".join(result.reports)
    assert f"decoration layer: PRESENT, stamp decorate/{DECORATE_VERSION}" in text, text
    assert "tNoteDeco=8" in text, text
    assert "decorated movements: 1; degree withheld (no clean catalogue key) on 1" in text


def check_an_undecorated_corpus_certifies_green_and_reports_the_absence(tmp_path) -> None:
    conn, db_path, sources = build_valid(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]
    assert any(r.startswith("decoration layer: ABSENT") for r in result.reports)


def check_every_decoration_table_is_classified() -> None:
    """The coverage guard, as a test rather than a comment: a table added to the layer
    without being declared per-movement or sparse would escape invariant 13 silently."""
    assert set(_PER_MOVEMENT) | set(_SPARSE) == set(DECO_TABLES)
    assert not set(_PER_MOVEMENT) & set(_SPARSE)


# --- rejects: structure ------------------------------------------------------------

def check_a_partial_layer_is_rejected(tmp_path) -> None:
    """Half a layer reads downstream as an absence of facts, not an unfinished pass."""
    _rejects(tmp_path, ("DROP TABLE tSequenceCand",), phrase="is PARTIAL")


def check_a_row_for_a_non_canonical_movement_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET movement = 999 "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="no canonical encoding")


def check_a_decorated_junk_note_is_rejected(tmp_path) -> None:
    """A note marked as one that should not sound has no melodic fact to state."""
    _rejects(tmp_path,
             ("INSERT INTO tNoteJunk (note, reason) VALUES "
              "((SELECT MIN(note_id) FROM tNoteDeco), 'percussion')",),
             phrase="JUNK note")


def check_a_misattributed_actuator_is_rejected(tmp_path) -> None:
    """The read unit is GIVEN. An actuator that is not the note's own means every per-line
    fact above it was measured on the wrong line.

    The re-key made this the ONLY surviving anchoring clause, so it carries more weight than
    before: the foreign key guarantees the actuator EXISTS, never that it is this note's."""
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET actuator = (SELECT MAX(actuator) + 1 FROM tNoteDeco) "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="not the note's own")


def check_an_undecorated_sounding_note_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("DELETE FROM tNoteDeco WHERE note_id = (SELECT MAX(note_id) FROM tNoteDeco)",),
             phrase="undecorated")


def check_a_missing_per_movement_table_row_is_rejected(tmp_path) -> None:
    """tSlice may not be empty for a movement that has notes -- 'no slices' and 'not
    decorated' must not look the same downstream."""
    _rejects(tmp_path, ("DELETE FROM tSlice",), phrase="is empty for 1 of 1")


def check_a_span_for_a_silent_stream_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("INSERT INTO tStreamSpan (movement, actuator, ambitus_lo, ambitus_hi, "
              "tessitura_lo, tessitura_hi, register, derivation) SELECT movement, "
              "(SELECT MAX(actuator) + 1 FROM tStreamSpan), ambitus_lo, ambitus_hi, "
              "tessitura_lo, tessitura_hi, register, derivation FROM tStreamSpan LIMIT 1",),
             phrase="does not sound")


# --- rejects: withholding ----------------------------------------------------------

def check_a_metric_layer_withheld_where_the_beat_is_known_is_rejected(tmp_path) -> None:
    """The metre is refused for a whole source, so the weight is withheld for all of a
    movement's notes or none. A per-note withholding silently drops a Tier-1 fact."""
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET beat_strength = NULL, on_beat = NULL "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="disagree about being known")


def check_a_half_withheld_metric_pair_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET on_beat = NULL "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="on_beat and beat_strength disagree")


def check_a_guessed_span_bars_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("UPDATE tMovementMetric SET span_bars = NULL",),
             phrase="disagrees with whether its movement has any barred note")


def check_a_degree_on_a_keyless_work_is_rejected(tmp_path) -> None:
    """A guessed tonic mislabels every degree in the movement. The catalogue is the only
    authority, so a degree layer on a work it does not key is an invented key."""
    _rejects(tmp_path, ("UPDATE tNoteDeco SET degree = 1, inflection = 0",),
             phrase="catalogue key admits 0", work_key=None)


def check_a_partly_stated_degree_layer_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET degree = NULL "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="never partly")


def check_a_degree_without_its_inflection_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET inflection = NULL "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="withheld together")


# --- rejects: the melodic recount --------------------------------------------------

def check_a_flipped_mel_doubt_is_rejected(tmp_path) -> None:
    """The flag IS the doubt-forcing architecture: the strict view and decorate_read's
    missing default both branch on it, so a wrong one serves a harmonic interval as a step.
    Range-checking a boolean would never have caught this."""
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET mel_doubt = 1 - mel_doubt "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="disagrees with the notes it was derived from")


def check_a_melodic_field_withheld_off_a_line_end_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET mel_interval = NULL, leap_or_step = NULL, "
              "contour = NULL WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="not its stream's last note")


def check_a_split_melodic_triple_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tNoteDeco SET contour = NULL "
              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",),
             phrase="are present or absent together")


# --- rejects: provenance -----------------------------------------------------------

def check_two_derivation_stamps_in_one_layer_are_rejected(tmp_path) -> None:
    """The pass rebuilds the whole layer under one stamp, so a second id means rows survived
    an earlier run and no longer describe the same derivation."""
    _rejects(tmp_path,
             ("INSERT INTO tDerivation (pass, version, ran_at) "
              "VALUES ('decorate', '0.9.0', '2026-01-01T00:00:00')",
              "UPDATE tSlice SET derivation = (SELECT MAX(ID) FROM tDerivation)"),
             phrase="derivation stamps")


def check_a_foreign_pass_stamp_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("UPDATE tDerivation SET pass = 'interpret' WHERE ID = "
              "(SELECT DISTINCT derivation FROM tNoteDeco)",),
             phrase="is stamped by pass 'interpret'")


# --- rejects: the invariant-11 field rules over the layer ---------------------------

def _rejects_eleven(tmp_path, statement: str, *, phrase: str) -> None:
    conn, db_path, sources = build_decorated(tmp_path)
    conn.execute(statement)
    result = _run(tmp_path, conn, db_path, sources)
    eleven = [v for v in result.violations if v.invariant == 11]
    assert eleven, [(v.invariant, v.message) for v in result.violations]
    assert any(phrase in v.subject or phrase in v.message for v in eleven), \
        [(v.subject, v.message) for v in eleven]


def check_a_register_outside_its_vocabulary_is_rejected(tmp_path) -> None:
    _rejects_eleven(tmp_path, "UPDATE tStreamSpan SET register = 'middling'",
                    phrase="tStreamSpan.register")


def check_a_tessitura_outside_its_ambitus_is_rejected(tmp_path) -> None:
    """ambitus is the realised span and tessitura the central band INSIDE it (vocabulary
    S6); a tessitura outside its own ambitus is a quantile bug, not a wide line."""
    _rejects_eleven(tmp_path, "UPDATE tStreamSpan SET tessitura_lo = ambitus_lo - 1",
                    phrase="tStreamSpan.tessitura_lo")


def check_a_beat_strength_off_the_metric_ladder_is_rejected(tmp_path) -> None:
    _rejects_eleven(tmp_path, "UPDATE tNoteDeco SET beat_strength = 0.6 "
                              "WHERE note_id = (SELECT MIN(note_id) FROM tNoteDeco)",
                    phrase="tNoteDeco.beat_strength")


def check_a_parallel_motion_label_is_rejected(tmp_path) -> None:
    """`_classify` distinguishes only direction, and parallel is a subtype of similar --
    so 'parallel' in the column means the motion vocabulary changed without the rule."""
    _rejects_eleven(tmp_path, "UPDATE tMotion SET motion = 'parallel'",
                    phrase="tMotion.motion")


def check_an_undeclared_decoration_column_is_rejected(tmp_path) -> None:
    """The coverage clause over the layer: add a column without a rule and certify fails,
    so 'every decoration field is checked' stays falsifiable."""
    _rejects_eleven(tmp_path, "ALTER TABLE tSlice ADD COLUMN inversion INTEGER",
                    phrase="tSlice.inversion")
