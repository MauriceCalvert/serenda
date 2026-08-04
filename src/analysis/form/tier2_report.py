"""What the CORPUS states about a movement's tonal and formal architecture (#0258).

The corpus holds 359,829 rows of Tier-1/Tier-2 fact about a 77-movement prelude slice and
the engine read ONE of them, while the digests re-derived the same questions by heuristic
and handed the derivation to the interpreting agent as ground truth. This module is the
read.

**Every value carries `method` and `confidence`, and that is the module's whole
discipline.** Tier 2 is a DATED, CALIBRATED snapshot, not a derivation (`interpret_schema`:
"`confidence` is what a consumer thresholds; `method` is what it blames"). A report that
dropped them would launder a heuristic into a fact -- which is precisely #0257's defect one
layer down, and the reason two of the four layers below are printed with an explicit
warning rather than as findings:

  * `tSection` is a FIXED TEMPLATE. 1,210 of 1,230 movements carry the identical
    exordium/body/conclusion at confidence 0.4. Reading it buys the SHAPE OF THE TEMPLATE,
    not this movement's form.
  * `tMovementClass.method` is `authored-heuristic` for all 1,322 rows.

So this buys HARMONY and CADENCE; it does not buy form. Saying so in the output is the
point of the exercise.

**Reduction, ruled.** `tHarmony` holds dozens of rows for one prelude (about one chord
span per bar since the section-5.7 beat-windowed identifier; 424 for the same prelude
under the retired salami scorer) and a digest is not a dump: the raw rows are NEVER
printed. What is printed is the KEY-AREA PATH, the CADENCE LIST and the SECTION SPANS --
three summaries a reader can hold -- plus a per-movement count of the harmony rows behind
them so nobody mistakes the summary for the whole.

Reads only; a legacy DB or an un-interpreted canonical one yields the ABSENT line rather
than an exception, because "the corpus states nothing here" is a real answer and a
different one from "the corpus states this".
"""
from __future__ import annotations

import sqlite3

# Ordered as a reader wants them: the key journey, then where it arrives, then the (weak)
# span map. `tHarmony` is deliberately absent -- see the module docstring on reduction.
_KEY_AREAS = ("SELECT bar_lo, bar_hi, key, mode, method, confidence FROM tKeyArea "
              "WHERE movement = :movement ORDER BY bar_lo, bar_hi")
_CADENCES = ("SELECT bar, type, strength, is_final, key, method, confidence FROM tCadence "
             "WHERE movement = :movement ORDER BY bar, onset")
_SECTIONS = ("SELECT phase, bar_lo, bar_hi, kind, method, confidence FROM tSection "
             "WHERE movement = :movement ORDER BY bar_lo")
_CLASS = ("SELECT form_type, form_conf, idiom, idiom_conf, texture, texture_conf, method "
          "FROM tMovementClass WHERE movement = :movement")
# The RETURN question, and the reason the digest's own `~bX` marker could be deleted rather
# than merely silenced (#0259). Reduced the same way `tHarmony` is: 199 theme rows for one
# prelude is a dump, so what is printed is the head span, the per-role counts and the entry
# offsets -- which is what "does the head come back, and where?" actually needs.
_THEME_ROLES = ("SELECT role, COUNT(*), MIN(off_lo), MAX(off_hi), MIN(ref_lo), MAX(ref_hi),"
                " MIN(confidence), MAX(confidence), method FROM tTheme "
                "WHERE movement = :movement GROUP BY role ORDER BY role")
_THEME_ENTRIES = ("SELECT DISTINCT off_lo FROM tTheme WHERE movement = :movement "
                  "AND role IN ('subject', 'answer', 'head') ORDER BY off_lo")
_HARMONY_COUNT = "SELECT COUNT(*) FROM tHarmony WHERE movement = :movement"
_LAYER_TABLES = ("tKeyArea", "tCadence", "tSection", "tMovementClass", "tHarmony", "tTheme")
_ENTRIES_SHOWN = 12

# `tSection`'s template shape, measured on the 2026-08-02 corpus: 1,210 of 1,230 movements
# carry the identical three phases at this confidence. Named so the warning below states a
# number rather than an impression.
_TEMPLATE_CONFIDENCE = 0.4


def _has_layers(conn: sqlite3.Connection) -> bool:
    names = {str(r[0]) for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    return all(table in names for table in _LAYER_TABLES)


def _key_area_path(conn: sqlite3.Connection, movement: int) -> list[str]:
    # `tKeyArea.key` already reads 'C major', so the separate `mode` column is not printed
    # beside it -- 'C major major' is what naively concatenating the two produces.
    rows = conn.execute(_KEY_AREAS, {"movement": movement}).fetchall()
    if not rows:
        return ["KEY AREAS: none stated"]
    path = " -> ".join(f"b{lo}-{hi} {key} [{method} {conf:.2f}]"
                       for lo, hi, key, _mode, method, conf in rows)
    return [f"KEY AREAS ({len(rows)}): {path}"]


def _cadence_list(conn: sqlite3.Connection, movement: int) -> list[str]:
    rows = conn.execute(_CADENCES, {"movement": movement}).fetchall()
    if not rows:
        return ["CADENCES: none stated"]
    listed = " | ".join(
        f"b{bar} {ctype} str{strength}{' FINAL' if final else ''} in {key} "
        f"[{method} {conf:.2f}]"
        for bar, ctype, strength, final, key, method, conf in rows)
    return [f"CADENCES ({len(rows)}): {listed}"]


def _section_spans(conn: sqlite3.Connection, movement: int) -> list[str]:
    rows = conn.execute(_SECTIONS, {"movement": movement}).fetchall()
    if not rows:
        return ["SECTIONS: none stated"]
    spans = " | ".join(f"{phase} b{lo}-{hi} ({kind}) [{method} {conf:.2f}]"
                       for phase, lo, hi, kind, method, conf in rows)
    weak = all(float(conf) <= _TEMPLATE_CONFIDENCE for *_head, conf in rows)
    note = ("  (TEMPLATE -- 1,210 of 1,230 movements carry this identical "
            "exordium/body/conclusion at this confidence. It is the shape of the template, "
            "NOT this movement's form; do not report it as a finding.)")
    return [f"SECTIONS ({len(rows)}): {spans}"] + ([note] if weak else [])


def _classification(conn: sqlite3.Connection, movement: int) -> list[str]:
    row = conn.execute(_CLASS, {"movement": movement}).fetchone()
    if row is None:
        return ["CLASS: none stated"]
    form, form_c, idiom, idiom_c, texture, texture_c, method = row
    return [f"CLASS: form {form} [{form_c:.2f}] | idiom {idiom} [{idiom_c:.2f}] | "
            f"texture {texture} [{texture_c:.2f}] | method {method}",
            "  (method 'authored-heuristic' means a rule in this repository decided it, "
            "not a source. Weigh it as a hypothesis to test against the notes.)"]


def _themes(conn: sqlite3.Connection, movement: int) -> list[str]:
    """The thematic layer, reduced. This is what answers "does the head come back?" now that
    the digest's uncalibrated `~bX` marker is gone (#0259): that marker compared at most the
    first twelve onsets of a window position-wise, which is scale-free and rhythm-free, so
    any two arpeggio bars over related harmony matched -- it reported a da-capo return in 21
    of 77 preludes, including BWV 846, which is 35 bars of unbroken semiquavers.
    """
    rows = conn.execute(_THEME_ROLES, {"movement": movement}).fetchall()
    if not rows:
        return ["THEMES: none stated -- the corpus found no recurring head in this movement"]
    listed = " | ".join(
        f"{role} x{n} spans {lo:.3g}-{hi:.3g} (head {rlo:.3g}-{rhi:.3g}) "
        f"[{method} {cmin:.2f}-{cmax:.2f}]"
        for role, n, lo, hi, rlo, rhi, cmin, cmax, method in rows)
    entries = [float(r[0]) for r in conn.execute(_THEME_ENTRIES, {"movement": movement})]
    shown = ", ".join(f"{off:.3g}" for off in entries[:_ENTRIES_SHOWN])
    more = "" if len(entries) <= _ENTRIES_SHOWN else f", +{len(entries) - _ENTRIES_SHOWN} more"
    return [f"THEMES ({sum(int(r[1]) for r in rows)}): {listed}",
            f"  entry offsets (whole notes, subject/answer/head): {shown}{more}"]


def report(conn: sqlite3.Connection, movement: int) -> str:
    """The Tier-2 layers for one movement, with `method` and `confidence` on every value.

    ABSENT is a first-class answer: a legacy DB carries no Tier 2 at all, and a canonical
    one that has not been interpreted carries none yet. Both say so and return, because a
    reader must be able to tell "the corpus states nothing" from "the corpus states this".
    """
    head = [f"### Tier-2 layers, movement {movement}"]
    if not _has_layers(conn):
        return "\n".join(head + [
            "ABSENT: this corpus carries no Tier-2 interpretation layer. Nothing below is "
            "withheld -- there is nothing to withhold. (A legacy composer DB never has "
            "one; a canonical DB gets it from build_canonical.cmd phase 9.)"])
    harmony = int(conn.execute(_HARMONY_COUNT, {"movement": movement}).fetchone()[0])
    body = (_key_area_path(conn, movement) + _cadence_list(conn, movement)
            + _section_spans(conn, movement) + _themes(conn, movement)
            + _classification(conn, movement))
    tail = [f"HARMONY: {harmony} row(s) behind the key-area path above, deliberately not "
            f"printed -- a movement's chord rows are a dump, not a digest. Query "
            f"tHarmony directly if a specific bar needs its chord.",
            "",
            "EVERY value above carries its method and confidence because Tier 2 is a "
            "CALIBRATED snapshot, not a derivation: its labels may move between runs. "
            "Where a Tier-2 value and a heuristic in another digest disagree, THIS LAYER "
            "WINS -- it is what the corpus states -- but say which you used.",
            ""]
    return "\n".join(head + body + tail)
