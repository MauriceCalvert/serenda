"""Rejects for the decoration layer's WITHHOLDING gates -- metric, degree, melodic.

Split from `certify_decoration_test` under M008, along the same seam as the module
(`certify_withholding`, #0208). Each of these asks the one question a withholding can
get wrong: the layer may decline to state a fact, but it must decline CLEANLY, and a
half-withheld row is what would turn an honest absence into a lie.
"""
from __future__ import annotations

from certify_fixture import (build_decorated, build_valid,
                             catalogue_path, empty_exclusions, played_roots)
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_decorate import DECORATE_VERSION
from corpus.tools.canonical.certify_decoration import _PER_MOVEMENT, _SPARSE
from corpus.tools.canonical.decorate_schema import DECO_TABLES


def _run(tmp_path, conn, db_path, sources):
    conn.commit()
    conn.close()
    return certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                   exclusions_path=empty_exclusions(tmp_path),
                   catalogue_path=catalogue_path(tmp_path))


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
