"""Invariant 14 (+ its invariant-11 field rules) -- one reject fixture per clause.

Tier 2 is calibrated, so the gate cannot demand a particular LABEL -- a check that did would fail
on every recalibration and get switched off (E008). What it demands is internal consistency, and
each clause below is shown to fail: tamper with an interpreted corpus until one is violated, then
assert certify names invariant 14 and says why.

The accept pair mirrors invariant 13's: an interpreted corpus certifies GREEN with the layer's
coverage and verify tail visible, and a decorated-but-uninterpreted one also certifies green,
reporting the layer absent rather than failing it -- phase 9 is separately invocable, so a corpus
before it is a real state.
"""
from __future__ import annotations

from certify_fixture import (build_decorated, build_interpreted,
                             catalogue_path, empty_exclusions)
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.certify_interpret import _CORPUS_WIDE, _MOVEMENT_KEYED
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES


def _run(tmp_path, conn, db_path, sources):
    conn.commit()
    conn.close()
    return certify(db_path=db_path, sources_dir=sources,
                   exclusions_path=empty_exclusions(tmp_path),
                   catalogue_path=catalogue_path(tmp_path))


def _rejects(tmp_path, statements: tuple[str, ...], *, phrase: str,
             invariant: int = 14) -> None:
    conn, db_path, sources = build_interpreted(tmp_path)
    for statement in statements:
        conn.execute(statement)
    result = _run(tmp_path, conn, db_path, sources)
    named = [v for v in result.violations if v.invariant == invariant]
    assert named, ("invariant %d stayed silent; violations were %s"
                   % (invariant, [(v.invariant, v.message) for v in result.violations]))
    assert any(phrase in v.message or phrase in v.subject for v in named), \
        [(v.subject, v.message) for v in named]


# --- accept ------------------------------------------------------------------------

def check_an_interpreted_corpus_certifies_green(tmp_path) -> None:
    conn, db_path, sources = build_interpreted(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]


def check_the_report_shows_the_layer_and_its_verify_tail(tmp_path) -> None:
    """SPEC section 11: the report is gated too. A layer whose coverage and verify tail are invisible is a
    layer nobody can tell ran, let alone ran well."""
    conn, db_path, sources = build_interpreted(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]
    text = "\n".join(result.reports)
    assert "Tier-2 layer: PRESENT, run_date ['2026-07-30']" in text, text
    assert "Tier-2 coverage of 1 movements: key areas 1, harmony 1" in text, text
    assert "Tier-2 verify tail:" in text, text


def check_a_decorated_but_uninterpreted_corpus_certifies_green(tmp_path) -> None:
    conn, db_path, sources = build_decorated(tmp_path)
    result = _run(tmp_path, conn, db_path, sources)
    assert result.green, [v.message for v in result.violations]
    assert any(r.startswith("Tier-2 layer: ABSENT") for r in result.reports)


def check_every_tier2_table_is_classified() -> None:
    """The coverage guard, as a test: a table added to the layer without being declared
    movement-keyed or corpus-wide would escape invariant 14 silently."""
    assert set(_MOVEMENT_KEYED) | set(_CORPUS_WIDE) == set(INTERPRET_TABLES)
    assert not set(_MOVEMENT_KEYED) & set(_CORPUS_WIDE)


# --- rejects -----------------------------------------------------------------------

def check_a_partial_layer_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("DROP TABLE tSection",), phrase="is PARTIAL")


def check_an_unanchored_home_key_is_rejected(tmp_path) -> None:
    """The one check that ties the tonal spine to an external fact. Without it the detector
    grades itself."""
    _rejects(tmp_path,
             ("UPDATE tKeyArea SET key = 'F# major', mode = 'major' "
              "WHERE ID = (SELECT MIN(ID) FROM tKeyArea)",),
             phrase="its catalogue key is")


def check_a_dominant_without_its_leading_tone_is_rejected(tmp_path) -> None:
    """`function` labels dominant only when the chord holds the local leading tone, so this can
    only fail if the rule and the stored labels diverged -- which is exactly what a future edit to
    the function table would do silently."""
    _rejects(tmp_path,
             ("UPDATE tHarmony SET function = 'dominant', quality = 'minor' "
              "WHERE ID = (SELECT MIN(ID) FROM tHarmony)",),
             phrase="does not contain the local leading tone")


def check_two_final_cadences_are_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("INSERT INTO tCadence (movement, bar, onset, type, strength, is_final, key, "
              "method, confidence, run_date) SELECT movement, bar, onset, type, strength, 1, "
              "key, method, confidence, run_date FROM tCadence LIMIT 1",),
             phrase="other than exactly one is_final cadence")


def check_no_final_cadence_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("UPDATE tCadence SET is_final = 0",),
             phrase="other than exactly one is_final cadence")


def check_a_stale_distinctiveness_label_is_rejected(tmp_path) -> None:
    """The df threshold moving without the labels is the realistic failure: nothing else in the
    corpus would notice, and every downstream grammar would then quote the wrong cells."""
    _rejects(tmp_path,
             ("UPDATE tCell SET label = 'distinctive' WHERE label = 'genre-general'",
              "UPDATE tCell SET label = 'genre-general' WHERE ID = (SELECT MIN(ID) FROM tCell)",),
             phrase="disagrees with the df rule")


def check_a_df_above_the_witness_count_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("UPDATE tCell SET df = 99, tf = 99",),
             phrase="exceeds the")


def check_two_heads_in_one_movement_are_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
              "method, confidence, run_date) SELECT movement, actuator, off_lo, off_hi, 'head', "
              "ref_lo, ref_hi, method, confidence, run_date FROM tTheme LIMIT 1",),
             phrase="other than exactly one head")


def check_an_entry_pointing_at_no_head_is_rejected(tmp_path) -> None:
    _rejects(tmp_path,
             ("INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
              "method, confidence, run_date) SELECT movement, actuator, off_lo, off_hi, "
              "'subject', 99.0, 99.5, method, confidence, run_date FROM tTheme LIMIT 1",),
             phrase="is not its movement's head span")


def check_a_verify_tail_role_pointing_at_no_head_is_rejected(tmp_path) -> None:
    """The ref-span clause covers EVERY non-head role, not the two it was written for. When the
    verify tail landed (finding 0190) a check naming 'subject','answer' would have let three new
    roles arrive unchecked -- which is the failure mode, not the role."""
    _rejects(tmp_path,
             ("INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
              "method, confidence, run_date) SELECT movement, actuator, off_lo, off_hi, "
              "'ritornello', 99.0, 99.5, method, confidence, run_date FROM tTheme "
              "WHERE role = 'head'",),
             phrase="is not its movement's head span")


def check_a_movement_scoped_role_naming_a_stream_is_rejected(tmp_path) -> None:
    """An episode is the head's absence from the WHOLE texture, so naming one actuator for it is
    a location the label does not have."""
    _rejects(tmp_path,
             ("INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
              "method, confidence, run_date) SELECT movement, actuator, off_lo, off_hi, "
              "'episode', ref_lo, ref_hi, method, confidence, run_date FROM tTheme "
              "WHERE role = 'head'",),
             phrase="disagrees with the role")


def check_a_stream_role_without_an_actuator_is_rejected(tmp_path) -> None:
    """The other half of the same pair: the NULL is licensed for episodes ONLY, so a head with
    no actuator is an unwritten value rather than an absent fact (#0203)."""
    _rejects(tmp_path, ("UPDATE tTheme SET actuator = NULL WHERE role = 'head'",),
             phrase="disagrees with the role")


def check_an_unlicensed_null_actuator_is_rejected(tmp_path) -> None:
    """Invariant 11's side of it: the licence permits the NULL only where the role is movement
    scoped, and it is built from `interpret_theme.MOVEMENT_ROLES` rather than spelled out."""
    _rejects(tmp_path, ("UPDATE tTheme SET actuator = NULL WHERE role = 'head'",),
             phrase="tTheme.actuator", invariant=11)


def check_a_theme_role_outside_its_vocabulary_is_rejected(tmp_path) -> None:
    """The domain rule is built FROM `interpret_theme.THEME_ROLES`, so a role added to the
    writer moves the gate with it and one invented here fails."""
    _rejects(tmp_path, ("UPDATE tTheme SET role = 'coda' WHERE role = 'head'",),
             phrase="tTheme.role", invariant=11)


def check_an_unclassified_movement_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("DELETE FROM tMovementClass",), phrase="unclassified")


def check_a_class_outside_its_domain_is_rejected(tmp_path) -> None:
    """Invariant 11's side: the domain rule is built FROM `interpret_class.FORM_VOCABULARY`, so it
    cannot drift from the classifier it gates -- there is only one set."""
    _rejects(tmp_path, ("UPDATE tMovementClass SET form_type = 'rondo'",),
             phrase="tMovementClass.form_type", invariant=11)


def check_a_class_outside_its_vocabulary_is_rejected(tmp_path) -> None:
    """Invariant 14's side of the same set. A consumer switching on `form_type` would fall through
    silently on an unknown value, so both gates name it."""
    _rejects(tmp_path, ("UPDATE tMovementClass SET form_type = 'rondo'",),
             phrase="outside its declared vocabulary", invariant=14)


def check_a_confidence_outside_its_range_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("UPDATE tMovementClass SET texture_conf = 1.5",),
             phrase="tMovementClass.texture_conf", invariant=11)


def check_a_role_outside_its_vocabulary_is_rejected(tmp_path) -> None:
    _rejects(tmp_path, ("UPDATE tNoteRole SET role = 'ornament'",),
             phrase="tNoteRole.role", invariant=11)


def check_a_layer_running_without_its_input_is_rejected(tmp_path) -> None:
    """The cascade check: withholding flows DOWNWARD only. Harmony for a movement with no key
    area is a layer that ran on nothing and labelled it anyway."""
    _rejects(tmp_path, ("DELETE FROM tKeyArea",), phrase="Withholding cascades")


def check_two_run_dates_in_one_layer_are_rejected(tmp_path) -> None:
    """The pass rebuilds the whole layer, so a second date means rows survived an earlier snapshot
    and the table now mixes two calibrations of labels that get compared with each other."""
    _rejects(tmp_path,
             ("UPDATE tHarmony SET run_date = '2020-01-01' "
              "WHERE ID = (SELECT MIN(ID) FROM tHarmony)",),
             phrase="carries 2 run_dates")


def check_an_undeclared_tier2_column_is_rejected(tmp_path) -> None:
    """The coverage clause over the Tier-2 layer: add a column without a rule and certify fails,
    so 'every Tier-2 field is checked' stays falsifiable."""
    _rejects(tmp_path, ("ALTER TABLE tKeyArea ADD COLUMN certainty REAL",),
             phrase="tKeyArea.certainty", invariant=11)
