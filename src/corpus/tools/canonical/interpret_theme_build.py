"""T5 thematic layer: the writer for `tTheme` (six roles over one head).

Split out of `interpret_vocabulary` when the verify tail landed (finding 0190). The cells and
the themes still share ONE stream read -- `interpret_vocabulary.streams_of`, imported here rather
than re-implemented, which is the A007 property that module's docstring argues for. What they no
longer share is a module, because the theme half now carries the role partition, the verify tail
and T4's cadence read, and M008 caps a module at 80 SLOC.

NOT BAR-KEYED, so it runs for every movement including the ones whose metre the corpus refused.
Only the CADENCE-dependent roles thin out there: `_cadences` returns nothing for a movement T4
withheld, so no entry can be a `ritornello` and no gap can be disqualified by a cadence. That is
withholding, not defaulting -- the absence of a seam is never read as the absence of a return.

THE ROLES PARTITION THE SPANS. One row per labelled span, never two: `ritornello` is the
refinement of `subject` for an entry that also re-enters at a seam, and `answer` outranks it
because being the first entry in another stream is a fact about the exposition, not the seam.
Every non-head row's `ref_lo`/`ref_hi` is the head span -- including `episode`, whose whole
content is that THAT material is the one absent here -- so invariant 14 can demand it of all of
them rather than of two named roles.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_read, interpret_theme, interpret_theme_verify,
                                    interpret_vocabulary)
from corpus.tools.canonical.interpret_theme import Match, Stream
from corpus.tools.canonical.interpret_theme_verify import RoleSpan

logger = logging.getLogger("interpret_theme_build")

THEME_METHOD = "head-restatement"
_HEAD_CONF = 0.9
_ANSWER_CONF = 0.5
_THEME_CONF = {"exact": 0.85, "contour": 0.5}
_EPS = 1e-9
_INSERT = ("INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
           "method, confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)")


def build_themes(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tTheme`; returns counts by role."""
    report = {"movements": 0, "no_head": 0}
    report.update({role: 0 for role in sorted(interpret_theme.THEME_ROLES)})
    for ref in interpret_read.movements(conn):
        streams = [s for s in interpret_vocabulary.streams_of(
            interpret_read.notes(conn, ref.movement)) if len(s[2]) > interpret_theme.HEAD]
        rows = _theme_rows(movement=ref.movement, streams=streams, run_date=run_date,
                           cadences=_cadences(conn, ref.movement), report=report) \
            if streams else None
        if rows is None:
            report["no_head"] += 1
            continue
        conn.executemany(_INSERT, rows)
        report["movements"] += 1
    conn.commit()
    logger.info("T5 themes: %s", report)
    return report


def _theme_rows(*, movement: int, streams: list[Stream], cadences: list[float], run_date: str,
                report: dict[str, int]) -> list[tuple] | None:
    head_actuator, ivs, offs, doubts = min(streams, key=lambda s: (s[2][0], s[0]))
    head = interpret_theme.head_ivs(ivs, doubts)
    if head is None:
        return None
    head_lo, head_hi = offs[0], offs[interpret_theme.HEAD]
    matches = sorted(
        (m for actuator, s_ivs, s_offs, s_doubts in streams
         for m in interpret_theme.restatements(head, actuator, s_ivs, s_offs, s_doubts,
                                               interpret_theme.is_shapely(head))
         if not (actuator == head_actuator and abs(m.off_lo - head_lo) < _EPS)),
        key=lambda x: (x.off_lo, x.actuator))
    spans = [RoleSpan(head_actuator, head_lo, head_hi, "head", _HEAD_CONF)]
    spans += _entry_spans(matches=matches, cadences=cadences, head_actuator=head_actuator)
    spans += _tail_spans(matches=matches, streams=streams, cadences=cadences,
                         head_actuator=head_actuator, head_lo=head_lo, head_hi=head_hi)
    for span in spans:
        report[span.role] += 1
    return [(movement, s.actuator, s.off_lo, s.off_hi, s.role, head_lo, head_hi, THEME_METHOD,
             s.confidence, run_date) for s in spans]


def _entry_spans(*, matches: list[Match], cadences: list[float],
                 head_actuator: int) -> list[RoleSpan]:
    """subject / answer / ritornello -- a partition over the restatements, in that precedence."""
    ritornelli = interpret_theme_verify.returns(matches, cadences)
    out: list[RoleSpan] = []
    answered = False
    for i, m in enumerate(matches):
        role, conf = "subject", _THEME_CONF[m.quality]
        if not answered and m.actuator != head_actuator:
            role, conf, answered = "answer", _ANSWER_CONF, True
        elif i in ritornelli:
            role, conf = "ritornello", interpret_theme_verify.RETURN_CONF
        out.append(RoleSpan(m.actuator, m.off_lo, m.off_hi, role, conf))
    return out


def _tail_spans(*, matches: list[Match], streams: list[Stream], cadences: list[float],
                head_actuator: int, head_lo: float, head_hi: float) -> list[RoleSpan]:
    """episode (movement-scoped) + countersubject (against the answer, if it recurs)."""
    covered = [(head_lo, head_hi)] + [(m.off_lo, m.off_hi) for m in matches]
    out = interpret_theme_verify.episodes(covered, cadences, max(s[2][-1] for s in streams),
                                          head_hi - head_lo)
    answer = next((m for m in matches if m.actuator != head_actuator), None)
    if answer is None:
        return out
    lead = next(s for s in streams if s[0] == head_actuator)
    return out + interpret_theme_verify.countersubject(lead=lead, answer=answer, entries=matches,
                                                       streams=streams)


def _cadences(conn: sqlite3.Connection, movement: int) -> list[float]:
    """T4's INTERIOR cadence onsets, in offset order.

    Empty for a movement T4 withheld, which withholds the `ritornello` role with it. The final
    cadence is excluded on purpose: an entry after the last cadence is a coda, not a return.
    """
    return [float(onset) for (onset,) in conn.execute(
        "SELECT onset FROM tCadence WHERE movement = ? AND is_final = 0 ORDER BY onset",
        (movement,))]
