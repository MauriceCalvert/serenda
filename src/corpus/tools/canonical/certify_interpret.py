"""Invariant 14 -- TIER-2 FAITHFULNESS: the interpretation agrees with what it was derived from.

The Tier-2 equivalent of invariant 13, and it has to be a DIFFERENT KIND of gate, because Tier 2
has a different contract. Tier 1 is exact, so 13 can recount a flag and demand the same answer.
Tier 2 is calibrated (E008) -- re-running may move labels -- so a gate that demanded a particular
label would fail on every recalibration and be switched off. What IS checkable is INTERNAL
CONSISTENCY: a label must agree with the rule that produced it, with the corpus fact it claims,
and with its own siblings.

Ported from the retired `analysis/interpret/certify.py`, which ran as a standalone assert-or-throw
script. Folded into `canonical_certify` instead, because the reason to have a gate is that the
build cannot finish without it -- a gate nobody runs is a gate that proves nothing.

Three layer states, as for invariant 13: ABSENT is reported (Tier 2 is separately invocable, and a
decorated-but-uninterpreted corpus is a real state), PARTIAL is a violation, PRESENT is checked.

What is checked, and why each one can actually fail:

  * HOME ANCHORING. A movement whose work states one clean catalogue key must have its earliest
    key area in that key, compared BY PITCH CLASS (the corpus mixes A-flat and G-sharp spellings,
    so a string compare would report every enharmonic as a fault). This is the one check that ties
    the tonal spine to an external fact; without it the detector grades itself.
  * DOMINANT IMPLIES A LEADING TONE. `interpret_harmony.function` labels `dominant` only when the
    chord contains the local leading tone, so this holds BY CONSTRUCTION -- which is exactly why
    it is worth gating: it is the clause that would silently lapse if the function rules were
    edited, and in minor it is what stops a natural-subtonic triad reading as a dominant.
  * ONE FINAL CADENCE per movement that has cadences at all (D017).
  * DISTINCTIVENESS AGREES WITH ITS OWN RULE. Every `tCell.label` is recomputed from `df` and the
    witness count. A stored label that disagrees means the df threshold moved without the labels.
  * ONE HEAD per movement with themes; a subject or answer must point at its head's span.
  * IN-VOCABULARY CLASSES, one row per movement, and every axis confidence in 0..1.
  * WITHHOLDING CASCADES DOWNWARD, never upward: roles only where there is harmony, harmony only
    where there are key areas. A row deeper in the chain than its own input is a layer that ran
    on nothing.
  * ONE run_date per layer -- a second means rows survived an earlier snapshot and the layer now
    mixes two calibrations.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import Violation
from corpus.tools.canonical.decorate_key import parse_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.interpret_cells import label as cell_label
from corpus.tools.canonical.interpret_chords import chord_pcs
from corpus.tools.canonical.interpret_class import (FORM_VOCABULARY, IDIOM_VOCABULARY,
                                                    TEXTURE_VOCABULARY)
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES, present_tables
from corpus.tools.canonical.interpret_theme import MOVEMENT_ROLES

INVARIANT = 14
# Built FROM the vocabulary rather than spelled out again: a role added to `interpret_theme`
# must move this gate with it, or the gate silently stops gating (the `_in` lesson).
_MOVEMENT_ROLE_SQL = ", ".join(f"'{role}'" for role in sorted(MOVEMENT_ROLES))
# Every Tier-2 table carries a run_date; the movement-keyed ones also carry a movement. tCell is
# the corpus-wide aggregate and has no movement, which is why the roster is split rather than
# assumed -- and the split is asserted against the schema so a new table must be classified.
_MOVEMENT_KEYED: tuple[str, ...] = ("tKeyArea", "tHarmony", "tNoteRole", "tCadence",
                                    "tSection", "tCellOccurrence", "tTheme",
                                    "tMovementClass")
_CORPUS_WIDE: tuple[str, ...] = ("tCell",)
assert set(_MOVEMENT_KEYED) | set(_CORPUS_WIDE) == set(INTERPRET_TABLES), (
    f"the Tier-2 certify roster has drifted from the schema: "
    f"{sorted(set(INTERPRET_TABLES) ^ (set(_MOVEMENT_KEYED) | set(_CORPUS_WIDE)))} is "
    f"classified in one place and not the other. Every Tier-2 table must be declared either "
    f"movement-keyed or corpus-wide.")
# (layer, input layer) -- the withholding cascade. A row in the left table for a movement with no
# row in the right one means the layer ran without its input.
_CASCADE: tuple[tuple[str, str], ...] = (("tHarmony", "tKeyArea"), ("tNoteRole", "tHarmony"),
                                         ("tSection", "tKeyArea"))


def check_interpretation(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    """Invariant 14 over whatever Tier-2 layer this DB carries."""
    present = present_tables(conn)
    if not present:
        return [], ["Tier-2 layer: ABSENT -- phase 9 has not run over this DB, so no "
                    "interpretation is stored and invariant 14 checked nothing"]
    missing = sorted(set(INTERPRET_TABLES) - present)
    if missing:
        return [Violation(invariant=INVARIANT, subject="Tier-2 layer", message=(
            f"is PARTIAL: {len(present)} of {len(INTERPRET_TABLES)} tables exist, missing "
            f"{missing}. Re-run canonical_interpret over this DB"))], [
            f"Tier-2 layer: PARTIAL, {sorted(present)} present"]
    found = _check_home_anchor(conn)
    found += _check_dominant_leading_tone(conn)
    found += _check_final_cadence(conn)
    found += _check_distinctiveness(conn)
    found += _check_themes(conn)
    found += _check_classes(conn)
    found += _check_cascade(conn)
    found += _check_snapshot(conn)
    return found, _reports(conn)


def _check_home_anchor(conn: sqlite3.Connection) -> list[Violation]:
    """A catalogued key must BE the movement's opening key area (compared by pitch class)."""
    found = []
    for movement, work_key, key, mode in conn.execute(
            "SELECT m.ID, w.work_key, "
            "(SELECT k.key FROM tKeyArea k WHERE k.movement = m.ID ORDER BY k.bar_lo LIMIT 1), "
            "(SELECT k.mode FROM tKeyArea k WHERE k.movement = m.ID ORDER BY k.bar_lo LIMIT 1) "
            "FROM vMovement m JOIN tWork w ON w.ID = m.work"):
        catalogue = parse_key(work_key)
        if catalogue is None or key is None:
            continue                     # no catalogue key, or the layer was withheld: both legal
        if name_to_pc(str(key).split()[0]) != catalogue[0] or str(mode) != catalogue[1]:
            found.append(Violation(invariant=INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"opens in key area {key!r} but its catalogue key is {work_key!r}. The home key "
                f"is TAKEN from the catalogue, not detected (operator ruling 2026-07-22), so a "
                f"disagreement means the anchoring did not run -- the detector is grading "
                f"itself")))
    return found


def _check_dominant_leading_tone(conn: sqlite3.Connection) -> list[Violation]:
    """Every `dominant` span contains its local leading tone."""
    bad = [(local_key, root, quality) for local_key, root, quality in conn.execute(
        "SELECT local_key, root_pc, quality FROM tHarmony WHERE function = 'dominant'")
        if (name_to_pc(str(local_key).split()[0]) - 1) % 12
        not in chord_pcs(int(root), str(quality))]
    if not bad:
        return []
    return [Violation(invariant=INVARIANT, subject="tHarmony", message=(
        f"labels {len(bad)} span(s) 'dominant' whose chord does not contain the local leading "
        f"tone (first: {bad[0]}). The function rule requires it, so this cannot happen unless "
        f"the rule and the stored labels have diverged -- and in minor it is what stops a "
        f"natural-subtonic triad reading as a dominant"))]


def _check_final_cadence(conn: sqlite3.Connection) -> list[Violation]:
    """Exactly one is_final cadence per movement that has any (D017)."""
    bad = int(conn.execute(
        "SELECT COUNT(*) FROM (SELECT movement FROM tCadence GROUP BY movement "
        "HAVING SUM(is_final) != 1)").fetchone()[0])
    if not bad:
        return []
    return [Violation(invariant=INVARIANT, subject="tCadence", message=(
        f"gives {bad} movement(s) other than exactly one is_final cadence. A movement closes "
        f"once; 'unknown' is the type for an unrecognised close, never a missing row, so the "
        f"verify tail stays countable"))]


def _check_distinctiveness(conn: sqlite3.Connection) -> list[Violation]:
    """Every cell's label recomputed from its own df and the witness count."""
    witnesses = int(conn.execute(
        "SELECT COUNT(DISTINCT movement) FROM tCellOccurrence").fetchone()[0])
    if not witnesses:
        return []
    bad = sum(1 for df, stored in conn.execute("SELECT df, label FROM tCell")
              if str(stored) != cell_label(int(df), witnesses))
    over = int(conn.execute("SELECT COUNT(*) FROM tCell WHERE df > ?",
                            (witnesses,)).fetchone()[0])
    found = []
    if bad:
        found.append(Violation(invariant=INVARIANT, subject="tCell", message=(
            f"stores a distinctiveness label on {bad} cell(s) that disagrees with the df rule "
            f"over {witnesses} witness movements -- the threshold moved without the labels")))
    if over:
        found.append(Violation(invariant=INVARIANT, subject="tCell", message=(
            f"has {over} cell(s) whose df exceeds the {witnesses} movements that carry any cell "
            f"at all; df counts DISTINCT movements, so it cannot")))
    return found


def _check_themes(conn: sqlite3.Connection) -> list[Violation]:
    """One head per movement with themes; every other row points at it and is sited correctly.

    The ref-span clause covers EVERY non-head role, not the two it was written for: the verify
    tail (finding 0190) added ritornello, countersubject and episode, and all three are claims
    about the same head -- an episode's whole content is which material is absent. Naming roles
    here is what would let a new one arrive unchecked.
    """
    heads = int(conn.execute(
        "SELECT COUNT(*) FROM (SELECT movement FROM tTheme GROUP BY movement "
        "HAVING SUM(role = 'head') != 1)").fetchone()[0])
    orphans = int(conn.execute(
        "SELECT COUNT(*) FROM tTheme t WHERE t.role <> 'head' AND NOT EXISTS "
        "(SELECT 1 FROM tTheme h WHERE h.movement = t.movement AND h.role = 'head' "
        "AND h.off_lo = t.ref_lo AND h.off_hi = t.ref_hi)").fetchone()[0])
    sited = int(conn.execute(
        f"SELECT COUNT(*) FROM tTheme x WHERE (x.actuator IS NULL) <> "
        f"(x.role IN ({_MOVEMENT_ROLE_SQL}))").fetchone()[0])
    found = []
    if heads:
        found.append(Violation(invariant=INVARIANT, subject="tTheme", message=(
            f"gives {heads} movement(s) other than exactly one head. Every entry is a "
            f"restatement OF something, so a movement with entries and no single head has "
            f"nothing they restate")))
    if orphans:
        found.append(Violation(invariant=INVARIANT, subject="tTheme", message=(
            f"has {orphans} non-head row(s) whose ref span is not its movement's head span -- "
            f"the reference points at a figure that was never labelled the head")))
    if sited:
        found.append(Violation(invariant=INVARIANT, subject="tTheme.actuator", message=(
            f"disagrees with the role on {sited} row(s): a movement-scoped role "
            f"({sorted(MOVEMENT_ROLES)}) must carry NO actuator and every other role must carry "
            f"one. A stream named on a movement-wide label is a location the label does not "
            f"have; a missing one on a stream role is an unwritten value")))
    return found


def _check_classes(conn: sqlite3.Connection) -> list[Violation]:
    """One in-vocabulary class row per movement, confidences in range."""
    found = []
    uncovered = int(conn.execute(
        "SELECT COUNT(*) FROM vMovement m WHERE NOT EXISTS "
        "(SELECT 1 FROM tMovementClass c WHERE c.movement = m.ID)").fetchone()[0])
    if uncovered:
        found.append(Violation(invariant=INVARIANT, subject="tMovementClass", message=(
            f"leaves {uncovered} movement(s) unclassified. Every movement gets a row -- the "
            f"texture and idiom axes survive a withheld metre, and the form axis says so through "
            f"its confidence; an absent row cannot be told from a pass that never reached it")))
    for column, vocabulary in (("form_type", FORM_VOCABULARY), ("texture", TEXTURE_VOCABULARY),
                               ("idiom", IDIOM_VOCABULARY)):
        bad = [str(v) for (v,) in conn.execute(
            f"SELECT DISTINCT {column} FROM tMovementClass") if str(v) not in vocabulary]
        if bad:
            found.append(Violation(invariant=INVARIANT,
                                   subject=f"tMovementClass.{column}", message=(
                f"holds {sorted(bad)}, outside its declared vocabulary "
                f"{sorted(vocabulary)} -- a consumer switching on this column would fall "
                f"through silently")))
    out_of_range = int(conn.execute(
        "SELECT COUNT(*) FROM tMovementClass WHERE form_conf NOT BETWEEN 0 AND 1 "
        "OR idiom_conf NOT BETWEEN 0 AND 1 OR texture_conf NOT BETWEEN 0 AND 1 "
        "OR confidence NOT BETWEEN 0 AND 1").fetchone()[0])
    if out_of_range:
        found.append(Violation(invariant=INVARIANT, subject="tMovementClass", message=(
            f"has {out_of_range} row(s) with a confidence outside 0..1; a confidence is what a "
            f"consumer thresholds, so one outside the range silently passes or fails every "
            f"threshold")))
    return found


def _check_cascade(conn: sqlite3.Connection) -> list[Violation]:
    """A layer may be withheld, but never present where its own input is absent."""
    found = []
    for layer, upstream in _CASCADE:
        stray = int(conn.execute(
            f"SELECT COUNT(DISTINCT x.movement) FROM {layer} x WHERE NOT EXISTS "
            f"(SELECT 1 FROM {upstream} u WHERE u.movement = x.movement)").fetchone()[0])
        if stray:
            found.append(Violation(invariant=INVARIANT, subject=layer, message=(
                f"has rows for {stray} movement(s) with no {upstream} row. Withholding cascades "
                f"DOWNWARD -- no metre, no bars, no key areas, no harmony -- so a row here "
                f"without its input is a layer that ran on nothing and labelled it anyway")))
    return found


def _check_snapshot(conn: sqlite3.Connection) -> list[Violation]:
    """One run_date per table: a layer must not mix two calibrations."""
    found = []
    for table in INTERPRET_TABLES:
        dates = [str(d) for (d,) in conn.execute(f"SELECT DISTINCT run_date FROM {table}")]
        if len(dates) > 1:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"carries {len(dates)} run_dates {sorted(dates)}. The pass rebuilds the whole "
                f"layer, so a second date means rows survived an earlier snapshot and the table "
                f"now mixes two calibrations of labels that are compared with each other")))
    return found


def _reports(conn: sqlite3.Connection) -> list[str]:
    """The legal states of a present Tier-2 layer, made visible (S11 gates the report too)."""
    counts = ", ".join(f"{t}={int(conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0])}"
                       for t in INTERPRET_TABLES)
    dates = sorted({str(d) for (d,) in conn.execute("SELECT DISTINCT run_date FROM tCell")})
    movements = int(conn.execute("SELECT COUNT(*) FROM vMovement").fetchone()[0])
    withheld = conn.execute(
        "SELECT (SELECT COUNT(DISTINCT movement) FROM tKeyArea), "
        "(SELECT COUNT(DISTINCT movement) FROM tHarmony), "
        "(SELECT COUNT(DISTINCT movement) FROM tNoteRole), "
        "(SELECT COUNT(DISTINCT movement) FROM tCadence), "
        "(SELECT COUNT(*) FROM tMovementClass WHERE occasion IS NULL), "
        "(SELECT COUNT(*) FROM tMovementClass WHERE confidence < 0.6)").fetchone()
    return [f"Tier-2 layer: PRESENT, run_date {dates or ['none (layer empty)']}",
            f"Tier-2 rows: {counts}",
            f"Tier-2 coverage of {movements} movements: key areas {int(withheld[0])}, harmony "
            f"{int(withheld[1])}, roles {int(withheld[2])}, cadences {int(withheld[3])}",
            f"Tier-2 verify tail: {int(withheld[4])} movements with no stated occasion, "
            f"{int(withheld[5])} classified below 0.6 confidence"]
