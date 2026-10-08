"""The decoration layer's WITHHOLDING gates -- metric, degree and melodic (SPEC section 11).

Split from `certify_decoration` under M008 (#0210's rule, #0208's occasion). The seam is real:
these three ask the same question -- "where the layer declines to state a fact, does it decline
CLEANLY?" -- while the checks left behind ask whether the layer is present, anchored and
stamped. A withholding is the corpus's honest absence, and a half-withheld row is the one shape
that would make it a lie.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import (DECORATION_INVARIANT,
                                                  Violation, scalar)
from corpus.tools.canonical.decorate_key import home_key


# `mel_interval` is the interval to the next note IN THE STREAM, so it is absent exactly on
# a stream's last note; `mel_doubt` marks a successor that is not a melodic one -- a chord
# partner (same onset, so the interval is harmonic) or an overrun gate (durationDoubt = 1,
# so the two sound together). Both are recomputed here from the given onset order.
# rk/n_at rank a note within its onset group, so `rk < n_at` IS "the next note in this
# stream shares my onset", tie-proof; srk/s_at do the same within the whole stream.
_MELODIC = """
    WITH s AS (
        SELECT d.mel_doubt AS md, d.mel_interval AS mi, d.leap_or_step AS ls,
               d.contour AS ct, n.durationDoubt AS dd,
               ROW_NUMBER() OVER (PARTITION BY d.movement, d.actuator, n.rawOffset
                                  ORDER BY n.midiNote) AS rk,
               COUNT(*)     OVER (PARTITION BY d.movement, d.actuator, n.rawOffset) AS n_at,
               ROW_NUMBER() OVER (PARTITION BY d.movement, d.actuator
                                  ORDER BY n.rawOffset, n.midiNote) AS srk,
               COUNT(*)     OVER (PARTITION BY d.movement, d.actuator) AS s_at
        FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id)
    SELECT COUNT(*) FILTER (WHERE md <> (CASE WHEN srk = s_at THEN 0
                                             WHEN dd = 1 OR rk < n_at THEN 1 ELSE 0 END)),
           COUNT(*) FILTER (WHERE (mi IS NULL) <> (srk = s_at)),
           COUNT(*) FILTER (WHERE (mi IS NULL) <> (ls IS NULL)
                               OR (mi IS NULL) <> (ct IS NULL))
    FROM s
"""


def _check_metric_withholding(conn: sqlite3.Connection) -> list[Violation]:
    """The metric layer is withheld EXACTLY where the corpus refused a metre.

    `beat` is NULL for all of a source's notes when its metre map is unusable (phase 4), and
    the decorator withholds `beat_strength`/`on_beat` from precisely those notes. Serving a
    weight for a note whose bar position the corpus declines to state would be an invented
    metre -- the SPEC section 0 sin this corpus exists to retire -- and withholding one where the beat
    IS known silently drops a Tier-1 fact."""
    checks = (
        ("holds {n} row(s) where beat_strength and the note's own beat disagree about "
         "being known: the weight is withheld exactly when the corpus refused the metre, "
         "so one present without the other is either an invented metre or a lost fact",
         "SELECT COUNT(*) FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id "
         "WHERE (n.beat IS NULL) <> (d.beat_strength IS NULL)"),
        ("holds {n} row(s) where on_beat and beat_strength disagree about being known -- "
         "they are one withheld layer and go together",
         "SELECT COUNT(*) FROM tNoteDeco "
         "WHERE (on_beat IS NULL) <> (beat_strength IS NULL)"),
    )
    found = [Violation(invariant=DECORATION_INVARIANT, subject="tNoteDeco",
                       message=message.format(n=count))
             for message, sql in checks if (count := scalar(conn, sql))]
    mixed = scalar(conn, (
        "SELECT COUNT(*) FROM (SELECT movement FROM tNoteDeco GROUP BY movement "
        "HAVING COUNT(beat_strength) NOT IN (0, COUNT(*)))"))
    if mixed:
        found.append(Violation(invariant=DECORATION_INVARIANT, subject="tNoteDeco", message=(
            f"metric-decorates {mixed} movement(s) only in part. A metre is refused for a "
            f"whole source, so the layer is present for all of a movement's notes or none "
            f"of them -- a mixture means the withholding rule was applied per note")))
    span = scalar(conn, (
        "SELECT COUNT(*) FROM tMovementMetric m WHERE (m.span_bars IS NULL) <> NOT EXISTS "
        "(SELECT 1 FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id "
        "WHERE d.movement = m.movement AND n.bar IS NOT NULL)"))
    if span:
        found.append(Violation(invariant=DECORATION_INVARIANT, subject="tMovementMetric", message=(
            f"holds {span} row(s) whose span_bars disagrees with whether its movement has "
            f"any barred note -- span_bars is withheld when the metre is refused, never "
            f"guessed from a note count")))
    return found
def _check_degree_withholding(conn: sqlite3.Connection) -> list[Violation]:
    """The degree layer is withheld EXACTLY where the catalogue states no clean key.

    The reason is read back through the pass's own predicate (`home_key`: the movement's own
    catalogue key, else its work's): what is being verified is not the parse but that the
    withholding honoured it. A guessed tonic mislabels every degree in the movement, and a degree
    layer silently present on a keyless work is exactly what that looks like."""
    keyed = {int(m): home_key(conn, int(m)) is not None
             for (m,) in conn.execute("SELECT ID FROM vMovement").fetchall()}
    found: list[Violation] = []
    for movement, notes, degrees, inflections in conn.execute(
            "SELECT movement, COUNT(*), COUNT(degree), COUNT(inflection) "
            "FROM tNoteDeco GROUP BY movement ORDER BY movement"):
        expected = int(notes) if keyed.get(int(movement)) else 0
        if int(degrees) != expected:
            found.append(Violation(invariant=DECORATION_INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"carries {degrees} of {notes} degrees but its catalogue key admits "
                f"{expected}: the degree layer is stated for a movement whose work names "
                f"one clean major/minor key and withheld for every other, never partly")))
        if int(inflections) != int(degrees):
            found.append(Violation(invariant=DECORATION_INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"carries {degrees} degrees but {inflections} inflections -- a degree and "
                f"its chromatic inflection are one fact and are withheld together")))
    return found
def _check_melodic_fields(conn: sqlite3.Connection) -> list[Violation]:
    """`mel_doubt` recounted from the onset order, and the melodic fields withheld exactly
    at line ends."""
    doubt, absent, together = conn.execute(_MELODIC).fetchone()
    messages = (
        (doubt, "stores mel_doubt on {n} row(s) that disagrees with the notes it was "
                "derived from. The flag IS the doubt-forcing architecture -- the strict "
                "view and decorate_read's missing default both branch on it -- so a wrong "
                "one serves a harmonic or overlapped interval as a plain melodic step"),
        (absent, "withholds mel_interval on {n} row(s) that is not its stream's last note, "
                 "or states one on a note that is. The interval is to the next note in the "
                 "stream, so its absence means exactly 'there is no next note'"),
        (together, "splits the three melodic fields on {n} row(s): mel_interval, "
                   "leap_or_step and contour are one derivation of one interval and are "
                   "present or absent together"),
    )
    return [Violation(invariant=DECORATION_INVARIANT, subject="tNoteDeco",
                      message=message.format(n=int(count)))
            for count, message in messages if count]
