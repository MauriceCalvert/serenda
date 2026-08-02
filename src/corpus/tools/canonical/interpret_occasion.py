"""The movement's OCCASION -- its named musical form -- read, never inferred (Tier 2, T6).

The retired T6 classifier took this from `tMeta.occasion`, a per-piece key-value row in
`bach.db`. Both are gone: `tMeta` was retired as a bag that cannot be constrained (SPEC section 9), and
the occasion has no column in the canonical schema. So the question the re-key had to answer is
what the corpus can actually STATE about a movement's form. Two things can, and both are given:

  1. **`tMovement.title`** -- the movement's own name, from its filename or a MIDI marker:
     '1.Prelude', '2.Fugue', 'Gigue', 'Contrapunctus 4'. Measured over the built corpus
     (2026-07-30): 823 of 1,226 movements carry a title, 403 carry none.
  2. **The work's `genre`**, read from `tWork.genre` and served as `vMovement.work_genre` --
     'fugue', 'invention', 'concerto', 'menuet', and for some works nothing at all. This used
     to be read from `docs/Tier6_Reference/bach_catalogue.yaml` at interpret time, with a
     `work_genres()` lookup keyed `(catalog_number, variant)`. Both are gone: E16 moved genre
     INTO the schema and E11 forbids joining to the catalogue at read time at all, because
     after the build the DB is authoritative. The deferral was recorded here when it was
     taken -- "the eventual home is a `tWork.genre` column at the next rebuild" -- and that
     rebuild has landed.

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

from corpus.tools.canonical.canonical_constants import is_work_container

# Form words, as they appear in a title or a catalogue genre, mapped to ONE spelling so the
# classifier's sets are matched against a single vocabulary. Both spellings of the pairs the
# corpus actually mixes are listed (menuet/minuet, duet/duetto, ciacona/chaconne): normalising
# by guesswork is what a table exists to avoid.
#
# The RULE, stated rather than left to be read off the rows: both spellings appear as KEYS,
# exactly ONE of them is the VALUE, and every value is its own fixed point. `minuet` mapped to
# itself until 2026-07-31 (#0223) -- against this very comment -- so `occasion` carried two
# spellings of the menuet, and a consumer that followed the comment and selected
# `occasion = 'menuet'` silently lost a movement, the query succeeding all the while.
# `check_every_canonical_spelling_is_its_own_fixed_point` makes that shape unreintroducible.
_FORMS: dict[str, str] = {
    # imitative
    # `fuge` is the GERMAN spelling and was missing until #0261, which is why 16 movements
    # titled exactly `Fuge` yielded no form word and fell through to their work's genre --
    # where the compound bug then called every one of them a prelude. Withholding alone would
    # have left them None, so the container rule and this row are one fix: the title states the
    # form, and the module's contract is to MATCH a stated form rather than withhold from one.
    "fugue": "fugue", "fuga": "fugue", "fuge": "fugue",
    "fughetta": "fughetta", "ricercar": "ricercar",
    "ricercare": "ricercar", "canzona": "canzona", "contrapunctus": "fugue",
    "invention": "invention", "canon": "canon", "duet": "duetto", "duetto": "duetto",
    # dances
    "allemande": "allemande", "courante": "courante", "corrente": "courante",
    "sarabande": "sarabande", "gigue": "gigue", "giga": "gigue", "gavotte": "gavotte",
    "bourree": "bourree", "menuet": "menuet", "minuet": "menuet", "passepied": "passepied",
    "loure": "loure", "rondeau": "rondeau", "entree": "entree", "polonaise": "polonaise",
    "ciacona": "ciacona", "chaconne": "ciacona", "passacaglia": "passacaglia",
    "partite": "partite", "variation": "variation", "air": "air",
    # free / other
    "prelude": "prelude", "praeludium": "prelude", "praembulum": "prelude",
    "fantasia": "fantasia", "toccata": "toccata", "sinfonia": "sinfonia",
    "concerto": "concerto", "aria": "aria", "chorale": "chorale", "capriccio": "capriccio",
}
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
    titles say '1.Prelude' and '2.Fugue'. A compound container genre is left to the title rather
    than split on the movement's ordinal -- 964 of 1,226 movements take their boundary from a
    FILENAME, so an ordinal is not a reliable index into the genre's parts, and #0253 measures
    eight works where it indexes nothing at all.

    Until #0261 that sentence was false: the compound genres were absent from `_CONTAINERS`, so
    the fallthrough reached `form_term('prelude-and-fugue')`, which takes the FIRST form word
    and returned 'prelude' for both halves. 88 movements took the first half of their pair and
    16 of them were titled `Fuge`. Withholding is the correct answer -- the corpus cannot tell
    which half a movement is without a reliable ordinal, and it has not got one.
    """
    from_title = form_term(movement_title)
    if from_title is not None:
        return from_title
    if not work_genre or is_work_container(work_genre):
        return None
    return form_term(work_genre)
