"""Invariant 15 -- does a movement's ORDINAL index the work? (findings 0253, 0254)

The invariants before this one ask whether the corpus is internally consistent. This one
asks a different question, and it is the question #0253 opened: certify was GREEN with a
foreign work admitted under BWV 988's number, with a five-note "Prelude" preferred over a
1,690-note one, and with a transcriber's email address standing as a movement. Every one
of those movements is internally consistent -- plausible notes, plausible bars -- so
nothing downstream could notice. **A gate that is green with all of that present is a gap
in the gate as much as in the data**, which is why the four fixtures the finding names are
here rather than in a test.

Each check is a PROPERTY of the built corpus, expressible without the loader:

    15a  no two preferred movements of one work hold the same music
    15b  no preferred movement holds under PREFERRED_SHARE_MIN of a REJECTED sibling's
         notes at the same ordinal
    15c  no movement title is an email address
    15d  no file plans more marker windows than its work's catalogue names, for a work
         the catalogue enumerates COMPLETELY
    15e  no preferred movement is one piece of music with another source family's
         movement at a different ordinal (`segmentation_witness`)

15d is the only one that needs an outside fact, and it takes it from the same
`bach_catalogue.yaml` the loader reads. `is_complete` is imported rather than restated:
the predicate's `n > 1` clause is load-bearing here too (a work whose catalogue names only
its opening movement attests no count), and a second copy would be a second source of
truth.
"""
from __future__ import annotations

import collections
import hashlib
import itertools
import re
import sqlite3

from corpus.tools.canonical.canonical_constants import PREFERRED_SHARE_MIN
from corpus.tools.canonical.catalogue_agreement import is_complete
from corpus.tools.canonical.catalogue_parse import parse_catalogue
from corpus.tools.canonical.certify_types import IDENTITY_INVARIANT, Violation
from corpus.tools.canonical.segmentation_witness import barred_movements

# A movement heading is prose; an address is not. Deliberately loose (`\S+@\S+\.\S+`) --
# it is the shape #0253 measured, and a stricter RFC-shaped pattern would buy nothing and
# could miss the next transcriber's variant.
_EMAIL = re.compile(r"\S+@\S+\.\S+")
_SHOWN = 5                       # named examples per violation; the count carries the rest

# The note stream itself, ordered so two encodings of one piece of music hash alike.
# #0253 proposes "identical note count AND identical first/last onset" as the cheap
# approximation; it is TOO cheap, measured -- BWV 142's two arias 'Jesu, dir sei Dank'
# and 'Jesu, dir sei Preis' both hold 1,876 notes over ticks 0..15,168 and are different
# music. A gate that names them would teach an operator to ignore it.
_PREFERRED_NOTES = """
    SELECT w.catalog || ' ' || w.catalog_number, m.ID, m.ordinal, n.onset_tick, n.midiNote
    FROM tMovement m JOIN tActuator a ON a.movement = m.ID
    JOIN tNote n ON n.actuator = a.ID
    JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    WHERE m.preferred = 1
    ORDER BY w.ID, m.ID, n.onset_tick, n.midiNote
"""
_SET_NOTES = """
    SELECT w.catalog || ' ' || w.catalog_number, m.ordinal, m.preferred, COUNT(n.ID)
    FROM tMovement m JOIN tActuator a ON a.movement = m.ID
    JOIN tNote n ON n.actuator = a.ID
    JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    GROUP BY m.ID
"""
# A four-part chorale VERSE's length, in quarters (#0254): 23 of the 25 chorale genres the
# 2026-08-02 authoring pass shipped span 38..131 and the two outliers are 11.5 and 1,892.
#
# RESTRICTED TO RECORD-DERIVED GENRES, and that restriction is measured rather than
# defensive. #0252 rule 2 lets a lone unattested movement inherit its WORK's genre, which
# took the `chorale` family from 25 movements to 83 -- the other 58 being organ chorale
# SETTINGS (the Leipzig chorales, the Orgelbuchlein, the Schubler), which are legitimately
# long: 21 of them span 204 to 1,003 quarters. The arithmetic below is about a four-part
# verse inside a vocal work, so applied to those it names 21 pieces of correct data and
# teaches an operator to ignore the line. `ordinal_authority = 'single'` IS rule 2's own
# precondition, so excluding it is exactly "the movements #0254 measured" -- and it leaves
# the check naming BWV 248/9 and BWV 227/1 and nothing else, which is what the finding says.
_CHORALE_QUARTERS_MIN = 30.0
_CHORALE_QUARTERS_MAX = 200.0
_CHORALE_SPANS = """
    SELECT v.catalog_number, v.ordinal,
           ROUND((SELECT MAX(n.rawOffset) - MIN(n.rawOffset) FROM tNote n
                  JOIN tActuator a ON a.ID = n.actuator WHERE a.movement = v.ID) * 4, 1)
    FROM vMovement v
    WHERE v.genre = 'chorale' AND v.ordinal_authority <> 'single' ORDER BY 3
"""
_MARKER_WINDOWS = """
    SELECT w.catalog, w.catalog_number, m.file, COUNT(*)
    FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    WHERE m.ordinal_authority = 'midi_marker' GROUP BY m.file
"""


def _v(subject: str, message: str) -> Violation:
    return Violation(invariant=IDENTITY_INVARIANT, subject=subject, message=message)


def _found(subject: str, bad: list[str], sentence: str) -> list[Violation]:
    if not bad:
        return []
    tail = "" if len(bad) <= _SHOWN else f", and {len(bad) - _SHOWN} more"
    return [_v(subject, f"{len(bad)} {sentence}: {'; '.join(sorted(bad)[:_SHOWN])}{tail}")]


def _same_music(conn: sqlite3.Connection) -> list[Violation]:
    """15a. One piece of music preferred at two ordinals of one work is counted twice by
    every statistic downstream -- BWV 1080's Contrapunctus 11 under two numbering schemes,
    BWV 1033's whole sonata admitted a second time as a fifth movement.

    EXACT, over the (onset_tick, midiNote) stream, not the count-and-span approximation
    the finding sketched: see `_PREFERRED_NOTES`. Streamed and hashed per movement, so the
    check costs one pass and holds one digest per preferred movement, never the notes.
    """
    digests: dict[str, dict[str, list[int]]] = collections.defaultdict(
        lambda: collections.defaultdict(list))
    for (work, _movement, ordinal), notes in itertools.groupby(
            conn.execute(_PREFERRED_NOTES), key=lambda r: (str(r[0]), int(r[1]), int(r[2]))):
        stream = b"".join(f"{tick},{midi};".encode() for *_head, tick, midi in notes)
        digests[work][hashlib.blake2b(stream, digest_size=16).hexdigest()].append(ordinal)
    bad = [f"{work} ordinals {sorted(ords)} hold an identical note stream"
           for work, by_digest in digests.items()
           for ords in by_digest.values() if len(ords) > 1]
    return _found("tMovement", bad, "work(s) hold one piece of music at two ordinals")


def _fragment_preferred(conn: sqlite3.Connection) -> list[Violation]:
    """15b. `quantise_quality` cannot see identity: a five-note window quantises
    perfectly. `selection_rules.yaml`'s `substantial` rule is the fix at source; this is
    the gate that would notice if it were removed or ranked wrongly."""
    sets: dict[tuple[str, int], list[tuple[int, int]]] = collections.defaultdict(list)
    for work, ordinal, preferred, notes in conn.execute(_SET_NOTES):
        sets[(str(work), int(ordinal))].append((int(preferred), int(notes)))
    bad: list[str] = []
    for (work, ordinal), members in sets.items():
        winner = next((n for pref, n in members if pref), None)
        largest = max(n for _, n in members)
        if winner is None or winner >= largest * PREFERRED_SHARE_MIN:
            continue
        bad.append(f"{work}/{ordinal} prefers {winner} note(s) over a sibling's {largest}")
    return _found("selection", bad, (
        f"preferred movement(s) hold under {PREFERRED_SHARE_MIN:.0%} of a rejected "
        f"sibling's notes at the same ordinal"))


def _email_titles(conn: sqlite3.Connection) -> list[Violation]:
    """15c. A MIDI text event carrying a transcriber's address was read as a movement
    label and then as a movement. `movement_rules.yaml`'s marker_junk is the fix at
    source; this gate is what makes its removal loud."""
    bad = [f"movement {mid} titled {title!r}"
           for mid, title in conn.execute(
               "SELECT ID, title FROM tMovement WHERE title IS NOT NULL")
           if _EMAIL.search(str(title))]
    return _found("tMovement.title", bad, "movement title(s) are an email address")


def _over_enumerated(conn: sqlite3.Connection, *, catalogue_path: str) -> list[Violation]:
    """15d. Eight marker windows for a six-movement suite is a mis-segmentation whatever
    the windows contain -- BWV 995, whose windows 1 and 2 captured 5 and 4 notes while the
    music slid into windows 7 and 8."""
    named: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for work in parse_catalogue(catalogue_path).works:
        named[(work.catalog, work.catalog_number)].extend(m.ordinal for m in work.movements)
    bad: list[str] = []
    for catalog, number, file_id, windows in conn.execute(_MARKER_WINDOWS):
        ordinals = tuple(named.get((str(catalog), str(number)), ()))
        if not is_complete(ordinals) or int(windows) <= len(ordinals):
            continue
        bad.append(f"{catalog} {number}: file {file_id} plans {windows} marker window(s) "
                   f"for a catalogue-enumerated {len(ordinals)} movement(s)")
    return _found("segmentation", bad, "file(s) out-split their work")


def _mixed_segmentation(conn: sqlite3.Connection) -> list[Violation]:
    """15e. A preferred movement that a segmentation witness bars: one piece of music under two
    ordinals of two source families, the coarser family's movement preferred all the same -- BWV
    915's ordinal 1 containing its ordinal 2, BWV 808's and 810's Gigues counted twice. The
    witness is `segmentation_witness`'s, the same reader selection uses to bar it (one source of
    truth, as `is_complete` is for 15d); this gate is what makes removing that bar loud."""
    barred = barred_movements(conn)
    preferred = {int(mid) for (mid,) in conn.execute("SELECT ID FROM tMovement WHERE preferred = 1")}
    bad = [why for mid, why in barred.items() if mid in preferred]
    return _found("segmentation", bad, "preferred movement(s) carry a segmentation witness")


def _chorale_spans(conn: sqlite3.Connection) -> list[str]:
    """#0254's arithmetic falsifier, and a REPORT rather than a violation -- deliberately.

    A four-part chorale verse is 40-130 quarters long; 23 of the 25 shipped `chorale`
    genres span 38 to 131 and two do not (BWV 248/9 at 11.5, BWV 227/1 at 1,892). Both
    are TRUE catalogue records sitting on the wrong music, because BWV 248's corpus
    ordinals are Part-local and BWV 227/1's file is the whole motet.

    It is not a violation because neither layer can be fixed from here and the finding
    rules out the fix that would silence it: deleting a true catalogue record to
    compensate for a corpus mis-join puts the repair in the wrong layer and loses the
    fact. Failing the build on it would therefore make the MANDATORY gate permanently red
    on a defect with no available fix -- which trains an operator to pass `--force`. So it
    is said out loud on every run, which is what certify's report channel is for, and the
    line goes away by itself when BWV 248 is re-ordinalled.
    """
    out: list[str] = []
    for number, ordinal, span in conn.execute(_CHORALE_SPANS):
        if span is not None and _CHORALE_QUARTERS_MIN <= span <= _CHORALE_QUARTERS_MAX:
            continue
        out.append(f"chorale genre on music spanning {span} quarters "
                   f"(BWV {number}/{ordinal}) -- outside {_CHORALE_QUARTERS_MIN}"
                   f"..{_CHORALE_QUARTERS_MAX}, so the ordinal does not index the work "
                   f"(finding 0254)")
    return out


def check_identity(conn: sqlite3.Connection, *,
                   catalogue_path: str) -> tuple[list[Violation], list[str]]:
    """Invariant 15, and its own report line so a GREEN run says the gate ran."""
    found = (_same_music(conn) + _fragment_preferred(conn) + _email_titles(conn)
             + _over_enumerated(conn, catalogue_path=catalogue_path) + _mixed_segmentation(conn))
    said = [f"invariant {IDENTITY_INVARIANT} (ordinal identity, findings 0253/0254): "
            f"{len(found)} violation(s)"]
    return found, said + _chorale_spans(conn)
