"""Segmentation witnesses: one piece of music under two ORDINALS in two source families.

E18 makes `(work, ordinal)` the competition set on the premise that two movements of one work
sharing an ordinal are the same music. That premise fails where two source families SEGMENT a
work differently, and then the converse also fails: one piece of music sits at two ordinals.
Measured over the 2026-10-06 corpus, it fails at 5 works, and it is finding 0217's disease
returned by another road.

- BWV 808: the named family numbers the suite 1-6 ('5.Gavotte 1 and 2', '6.Gigue'), the bwv
  family 1-8. Its '6.Gigue' was preferred at ordinal 6 AND the bwv Gigue at ordinal 8, so the
  Gigue was counted twice and the catalogue titled it 'Gavotte I'.
- BWV 810: the named '6.Gigue' beat the bwv Passepied II at ordinal 6.
- BWV 915: a 2-way named split (Toccata, Fugue) beside a 3-way bwv split. Ordinal 1 came from
  the first and ordinals 2-3 from the second, so ordinal 1 CONTAINED ordinal 2.
- BWV 807 and 895 carry the witness with only one side preferred today, one quality flip from
  the same fault.

A WITNESS is a stated-ordinal movement whose opening run (its first `_RUN` pitches in onset
order) recurs inside a stated-ordinal movement of ANOTHER family at a DIFFERENT ordinal. Within
one family a recurrence is the work's own: a da capo, a returning Gloria, Gavotte I written out
again after Gavotte II. Across two families it is one piece of music claimed twice. Which side is
wrong follows from how finely each family cuts the work:

- **One family finer** (more distinct stated ordinals): the COARSER segmentation's ordinals do not
  index the work, so each of its witnessed movements, needle or host, is BARRED from selection.
  This covers 807, 808, 810 and 915.
- **Equal cuts:** the families agree on the work's movements and the witness is one mis-cut FILE.
  The HOST, the movement holding another ordinal's opening, is barred. In BWV 895 the named
  '1.Prelude' holds 1,141 notes, the prelude and the fugue, against bwv's 293 + 809. Host-only cannot
  be the general rule: 915's bwv final fugue hosts the work's opening run legitimately, because its
  close restates it.
An assumed ordinal (`single`) is never a witness. It already loses to every stated ordinal
(`stated_ordinal`), and counting it would name every whole-work file beside its own per-movement
files (191 of the 204 raw witnesses) for nothing.

A genuine musical RETURN across two families witnesses too: 915's closing run restates its
opening, so the named Toccata's opening recurs inside the bwv final fugue. That is harmless wherever
the barred movement has a finer-family sibling at its own ordinal, which is the selection's only
use of the bar. Where it has none, `canonical_select` refuses rather than leave the set unread.

`_RUN = 12` is the measured run. Over the stated-ordinal pairs it finds exactly the five works
above and no within-work return (those are same-family by construction).
"""
from __future__ import annotations

import collections
import itertools
import sqlite3

from corpus.tools.canonical.canonical_constants import FILE_SOURCE_DCML, UNATTESTED_ORDINAL

_RUN = 12
_STATED = """
    SELECT w.ID, w.catalog || ' ' || w.catalog_number, f.source, m.ID, m.ordinal
    FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    WHERE m.ordinal_authority <> ? ORDER BY w.ID, m.ID
"""
_PITCHES = """
    SELECT n.midiNote FROM tNote n JOIN tActuator a ON a.ID = n.actuator
    WHERE a.movement = ? ORDER BY n.onset_tick, n.midiNote
"""


def barred_movements(conn: sqlite3.Connection) -> dict[int, str]:
    """movement id -> the sentence naming why it may not be preferred. Empty when none is."""
    barred: dict[int, str] = {}
    for _work, rows in itertools.groupby(conn.execute(_STATED, (UNATTESTED_ORDINAL,)),
                                         key=lambda r: int(r[0])):
        # A DCML score's ordinal is the CATALOGUE's, authored in dcml_sources.yaml and checked
        # against the music (dcml_programme.md S1): it cannot be mis-cut, so it neither witnesses
        # nor is witnessed. Counting it would make a third family wherever the played files already
        # disagree (807, 808, 810) and stop the rule, which reads two segmentations.
        movements = [(str(label), str(family), int(mid), int(ordinal))
                     for _w, label, family, mid, ordinal in rows if family != FILE_SOURCE_DCML]
        if len({m[1] for m in movements}) > 1:
            barred.update(_witnessed(conn, movements))
    return barred


def _witnessed(conn: sqlite3.Connection, movements: list[tuple[str, str, int, int]]) -> dict[int, str]:
    streams = {mid: bytes(p for (p,) in conn.execute(_PITCHES, (mid,))) for _l, _f, mid, _o in movements}
    pairs = [(a, b) for a, b in itertools.permutations(movements, 2)
             if a[1] != b[1] and a[3] != b[3] and len(streams[a[2]]) >= _RUN
             and streams[a[2]][:_RUN] in streams[b[2]]]
    if not pairs:
        return {}
    ordinals: dict[str, set[int]] = collections.defaultdict(set)
    for _label, family, _mid, ordinal in movements:
        ordinals[family].add(ordinal)
    witnessed = {family for a, b in pairs for family in (a[1], b[1])}
    counts = sorted((len(ordinals[f]), f) for f in witnessed)
    label = movements[0][0]
    assert len(counts) == 2, (
        f"{label}: {len(counts)} source families {sorted(witnessed)} witness one another; the rule "
        f"reads two segmentations. Pin the movements in operator_pins.yaml or exclude a family's "
        f"files in source_exclusions.yaml.")
    if counts[0][0] == counts[1][0]:
        return {b[2]: (f"{label} ordinal {b[3]} ({b[1]}) also holds {a[1]}'s ordinal {a[3]}: one "
                       f"file cut across two movements of an equally segmented work")
                for a, b in pairs}
    coarse, fine = counts[0][1], counts[1][1]
    return {m[2]: (f"{label} ordinal {m[3]} ({coarse}) is one piece of music with {fine}'s ordinal "
                   f"{other[3]}: the {coarse} segmentation does not index the work")
            for a, b in pairs for m, other in ((a, b), (b, a)) if m[1] == coarse}
