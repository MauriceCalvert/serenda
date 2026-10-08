"""The Tier-2 layer's HARMONIC gates -- home anchor, leading tone, final cadence.

Split from `certify_interpret` under M008 (#0208). The seam is what the check is ABOUT: these
three read the harmony the interpretation claims and ask whether it is possible music -- a
movement anchored in a key it never states, a dominant with no leading tone, a piece that ends
on no cadence. What is left behind asks structural questions about the layer itself: are its
themes distinct, do its classes come from the stated vocabularies, did each pass run after its
input. The beat-windowed identifier's own battery (spans, dyad residue, BWV 846 calibration,
the withholding band) lives in `certify_harmony_spans`, split out under the same rule.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import INTERPRETATION_INVARIANT, Violation
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.interpret_keyprofiles import key_name
from corpus.tools.canonical.interpret_chords import chord_pcs


def _check_home_anchor(conn: sqlite3.Connection) -> list[Violation]:
    """A catalogued key must BE the movement's opening key area (compared by pitch class)."""
    found = []
    for movement, work_key, key, mode in conn.execute(
            "SELECT m.ID, w.work_key, "
            "(SELECT k.key FROM tKeyArea k WHERE k.movement = m.ID ORDER BY k.bar_lo LIMIT 1), "
            "(SELECT k.mode FROM tKeyArea k WHERE k.movement = m.ID ORDER BY k.bar_lo LIMIT 1) "
            "FROM vMovement m JOIN tWork w ON w.ID = m.work").fetchall():
        catalogue = home_key(conn, int(movement))   # the movement's own catalogue key, else the work's
        if catalogue is None or key is None:
            continue                     # no catalogue key, or the layer was withheld: both legal
        if name_to_pc(str(key).split()[0]) != catalogue[0] or str(mode) != catalogue[1]:
            found.append(Violation(invariant=INTERPRETATION_INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"opens in key area {key!r} but its catalogue key is {key_name(*catalogue)!r}. The home key "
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
    return [Violation(invariant=INTERPRETATION_INVARIANT, subject="tHarmony", message=(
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
    return [Violation(invariant=INTERPRETATION_INVARIANT, subject="tCadence", message=(
        f"gives {bad} movement(s) other than exactly one is_final cadence. A movement closes "
        f"once; 'unknown' is the type for an unrecognised close, never a missing row, so the "
        f"verify tail stays countable"))]
