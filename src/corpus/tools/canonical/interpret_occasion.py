"""The movement's OCCASION -- its named musical form -- read, never inferred (Tier 2, T6).

The retired T6 classifier took this from `tMeta.occasion`, a per-piece key-value row in
`bach.db`. Both are gone: `tMeta` was retired as a bag that cannot be constrained (spec S9), and
the occasion has no column in the canonical schema. So the question the re-key had to answer is
what the corpus can actually STATE about a movement's form. Two things can, and both are given:

  1. **`tMovement.title`** -- the movement's own name, from its filename or a MIDI marker:
     '1.Prelude', '2.Fugue', 'Gigue', 'Contrapunctus 4'. Measured over the built corpus
     (2026-07-30): 823 of 1,226 movements carry a title, 403 carry none.
  2. **The catalogue's work `genre`** (`docs/Tier6_Reference/bach_catalogue.yaml`, the same file
     phase 1 parses) -- 'fugue', 'invention', 'concerto', 'menuet', and for 124 of 1,901 records
     nothing at all.

Neither is inference: this module MATCHES a known form word and otherwise WITHHOLDS. It never
derives a form from a section, a scoring or a note count, and it never falls back to a default.
A wrong occasion is worse than none, because T6's form axis is occasion-led -- a mislabelled
occasion propagates to a confident wrong form type, whereas an absent one drops the movement to
the structural-only branch, which is honest and says so through its confidence.

TEMPO MARKINGS ARE NOT FORMS (operator ruling 2026-07-30, carried by the catalogue's own header):
a tempo is an editorial performance indication that varies between sources. 'allegro' appears in
99 movement titles and the retired `_RITORN` set treated it as a ritornello occasion; it is
excluded here, and those movements now take the structural branch. That is a deliberate
behaviour change, not an omission.
"""
from __future__ import annotations

import re
import sqlite3

# Form words, as they appear in a title or a catalogue genre, mapped to ONE spelling so the
# classifier's sets are matched against a single vocabulary. Both spellings of the pairs the
# corpus actually mixes are listed (menuet/minuet, duet/duetto, ciacona/chaconne): normalising
# by guesswork is what a table exists to avoid.
_FORMS: dict[str, str] = {
    # imitative
    "fugue": "fugue", "fuga": "fugue", "fughetta": "fughetta", "ricercar": "ricercar",
    "ricercare": "ricercar", "canzona": "canzona", "contrapunctus": "fugue",
    "invention": "invention", "canon": "canon", "duet": "duetto", "duetto": "duetto",
    # dances
    "allemande": "allemande", "courante": "courante", "corrente": "courante",
    "sarabande": "sarabande", "gigue": "gigue", "giga": "gigue", "gavotte": "gavotte",
    "bourree": "bourree", "menuet": "menuet", "minuet": "minuet", "passepied": "passepied",
    "loure": "loure", "rondeau": "rondeau", "entree": "entree", "polonaise": "polonaise",
    "ciacona": "ciacona", "chaconne": "ciacona", "passacaglia": "passacaglia",
    "partite": "partite", "variation": "variation", "air": "air",
    # free / other
    "prelude": "prelude", "praeludium": "prelude", "praembulum": "prelude",
    "fantasia": "fantasia", "toccata": "toccata", "sinfonia": "sinfonia",
    "concerto": "concerto", "aria": "aria", "chorale": "chorale", "capriccio": "capriccio",
}
# Multi-movement containers: the genre names the WORK, not this movement, so it states nothing
# about the movement's own form and must not be read as if it did.
_CONTAINERS = frozenset({"suite", "partita", "sonata", "cantata", "mass", "passion",
                         "oratorio", "magnificat", "motet", "trio", "song"})
_WORD = re.compile(r"[A-Za-z]{3,}")


def form_term(text: str) -> str | None:
    """The first known form word in ``text``, or None. Case-insensitive, whole words only.

    First rather than last: a title reads outer-to-inner ('Prelude and Fugue No.1' names the
    pair), and where a movement title names two forms the corpus has already split them into two
    movements, each titled with its own ('1.Prelude', '2.Fugue').
    """
    for word in _WORD.findall(text):
        form = _FORMS.get(word.lower())
        if form is not None:
            return form
    return None


def occasion(movement_title: str, work_genre: str | None) -> str | None:
    """The movement's form: from its own title, else from the catalogue work genre, else None.

    The title wins because it is ABOUT this movement, whereas the genre is about the work: for a
    WTC prelude-and-fugue pair the genre says 'prelude-and-fugue' for both halves, while the
    titles say '1.Prelude' and '2.Fugue'. A hyphenated container genre is left to the title
    rather than split on the movement's ordinal -- 964 of 1,226 movements take their boundary
    from a FILENAME, so an ordinal is not a reliable index into the genre's parts.
    """
    from_title = form_term(movement_title)
    if from_title is not None:
        return from_title
    if not work_genre or work_genre.lower() in _CONTAINERS:
        return None
    return form_term(work_genre)


def work_genres(conn: sqlite3.Connection, catalogue_path: str) -> dict[tuple[str, str], str]:
    """(catalog_number, variant) -> catalogue genre, for the works this corpus holds.

    Read from the catalogue rather than from `tWork`, which has no genre column: adding one is a
    phase-1 change and therefore a corpus rebuild, which is on operator hold. The catalogue IS
    the authority phase 1 reads, so this is the same fact from the same place, not a second
    source -- and the eventual home is a `tWork.genre` column at the next rebuild.

    `variant` survives in the key only because vMovement still carries the column. The
    catalogue has no versions left to distinguish -- E12 collapsed them onto their
    number -- so every catalogue side of this join is variant '', and the pairing is a
    formality that goes with the column at the rebuild.
    """
    from corpus.tools.canonical.catalogue_parse import parse_catalogue
    held = {(str(n), str(v)) for n, v in conn.execute(
        "SELECT DISTINCT catalog_number, variant FROM vMovement")}
    return {(w.catalog_number, ""): w.genre
            for w in parse_catalogue(catalogue_path).works
            if (w.catalog_number, "") in held and w.genre}
