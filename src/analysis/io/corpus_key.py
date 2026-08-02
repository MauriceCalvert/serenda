"""The corpus's STATED home key for one movement -- Tier 1 catalogue, then Tier 2 detected.

Operator ruling 2026-07-22: a named piece takes its home key from the CATALOGUE, because the
catalogue is an external fact and a detected key is a judgement. TWO analysis legs need that
same precedence, and each had grown its own answer:

  * the GESTURE region -- a 29-d vector is measured relative to a tonic, so a guessed tonic
    rotates every histogram in it (`gesture_regions`, which is where this precedence was first
    written);
  * the DETECT pass -- every degree token in a decorated piece is spelled against the tonic, so
    a wrong home key shifts every device label on that movement, and does it invisibly because
    the labels stay internally consistent (finding #0232: the statistical guess disagreed with
    the corpus on 17 of 77 prelude-and-fugue openings).

So it is written ONCE, here (A007), and both legs read it.

The Tier-2 fallback is consulted only where the catalogue states nothing, and only where the
corpus has actually been interpreted: a corpus with no `tKeyArea` simply states fewer keys,
which is a smaller answer and not a wrong one. Reaching for a detected key where the catalogue
HAS one would be the reverse of the ruling.

A LEGACY-schema DB states NOTHING here. It carries neither the catalogue join nor `tKeyArea`,
and `vPiece.InferPitch` -- its only key-shaped column -- was measured unreliable and retired.
The caller decides what that silence means: the gesture region drops the piece, the DETECT pass
falls back to its statistical guess (`device_probe.piece_key`).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from analysis.io.corpus_provenance import is_canonical_schema
from common.constants import PITCH_CLASS_NAMES
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc

# The two things the corpus can be stating, named so a consumer can say which it read.
# Tier 1 is an external fact and Tier 2 is a judgement, so a digest that prints one
# without the other launders a heuristic into a fact -- the defect #0257 names one layer
# up, and the reason `StatedKey` carries an authority at all rather than just a key.
KEY_FROM_CATALOGUE = "catalogue"
KEY_FROM_KEY_AREA = "tier2-keyarea"


@dataclass(frozen=True)
class StatedKey:
    """What the corpus states about a movement's home key, and on whose authority.

    `tonic` is a pitch class rather than a name because that is what every consumer
    computes with; `name` is the same fact spelled for a human, in the INTERNAL sharp
    default (CLAUDE.md: `D#`, never `Eb` -- engraved output is a separate, enharmonic
    question).
    """
    tonic: int
    mode: str
    authority: str

    @property
    def name(self) -> str:
        return f"{PITCH_CLASS_NAMES[self.tonic]} {self.mode}"

# The Tier-2 opening area: `tKeyArea` is bar-keyed and its rows are the movement's key journey
# in order, so the FIRST one is the opening -- the same row `interpret_keyarea.anchor_home`
# rewrites when the catalogue does state a key.
_OPENING_AREA = ("SELECT key, mode FROM tKeyArea WHERE movement = :movement "
                 "ORDER BY bar_lo LIMIT 1")
_HAS_KEY_AREAS = "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'tKeyArea'"


def stated_key(conn: sqlite3.Connection, movement: int) -> "StatedKey | None":
    """What the corpus STATES about this movement's home key, or None.

    None means the corpus states no home key -- a legacy DB, an un-interpreted canonical one,
    or a movement whose catalogue key is absent or not one clean major/minor key (207 of the
    1,226 canonical movements). It is never a default: substituting C major for silence is the
    failure this refusal exists to prevent.

    It returns the AUTHORITY with the key (#0255). Both tiers answer the same question and
    they are not the same kind of answer -- the catalogue is an external fact, `tKeyArea` is
    this corpus's own reading -- so a consumer that prints one must be able to say which it
    got. Withholding that was how the harness came to hand an agent a derived value under a
    sentence claiming it was ground truth.
    """
    if not is_canonical_schema(conn):
        return None
    catalogue = home_key(conn, movement)
    if catalogue is not None:
        return StatedKey(tonic=catalogue[0], mode=catalogue[1],
                         authority=KEY_FROM_CATALOGUE)
    detected = _detected_key(conn, movement)
    if detected is None:
        return None
    return StatedKey(tonic=detected[0], mode=detected[1], authority=KEY_FROM_KEY_AREA)


def _detected_key(conn: sqlite3.Connection, movement: int) -> "tuple[int, str] | None":
    """The Tier-2 opening key area, or None when Tier 2 has not been built for it.

    `tKeyArea.key` is written by `interpret_keyprofiles.key_name`, whose spelling is the
    INTERNAL sharp default, so `name_to_pc` reads it exactly. It ASSERTS on a name it does not
    know rather than skipping the movement: the vocabulary is this corpus's own twelve, so an
    unknown one means the writer and the reader have diverged, and that must be loud.
    """
    if conn.execute(_HAS_KEY_AREAS).fetchone() is None:
        return None
    row = conn.execute(_OPENING_AREA, {"movement": movement}).fetchone()
    if row is None:
        return None
    return name_to_pc(str(row[0]).split()[0]), str(row[1])
