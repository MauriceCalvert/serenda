"""A movement's KEY, with the authority that decided it (finding 0241). Pure.

The key gets exactly the treatment `plan_metre` gives the metre: the catalogue wins
where it speaks, the MIDI fills the rest, and `authority` records which, so no consumer
has to guess what it is reading. Before this module the key had neither half -- the
catalogue key was parsed and dropped on the floor, and `tMovement.key_sig` held the raw
MIDI key-signature byte under a name readers took for a key.

That byte cannot carry a key even in principle:

  * it is a SIGNATURE. E-flat major and C minor are both "3 flats", and where the
    sequencer left the mode flag at zero the two are indistinguishable -- BWV 526, 528,
    537 and 538 each have two source files that disagree exactly that way.
  * its ABSENCE reads as C major. A file stating no key signature yields the zero-
    accidental default, so "the file said nothing" and "the file said C" are the same
    value. 223 of 1322 preferred movements were labelled exactly `C`.

Measured over the 184 single-movement works whose catalogue key is one clean major/minor
key: 74 (40%) of the MIDI readings CONTRADICT the catalogue. BWV 775 -- the D minor
Invention No. 4 -- read `C`, which is finding 0241's repro.

`key_sig` is left where it is, holding the byte: it is what the file said, and the
operator ruled (2026-08-01) that the fix is this field beside it, not its removal.

The engraved form here is the CATALOGUE's -- 'D minor', 'E-flat major' with the Unicode
accidental -- because that is what `decorate_key.parse_key` already reads, and L017
admits one spelling of a fact, not two. A catalogue key is stored VERBATIM, modal
('G Dorian') and ambiguous ('E major / C major') values included: coercing them would
invent a mode the catalogue declines to state, and the consumers that need one clean key
already withhold on a value they cannot parse.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import (KEY_AUTHORITY_CATALOGUE,
                                                        KEY_AUTHORITY_MIDI,
                                                        KEY_AUTHORITY_NONE)

# mido's key-signature vocabulary: a note name, an optional ASCII accidental, and 'm'
# for minor. Anything else is a byte this reader does not understand, and it throws
# rather than guessing -- the alternative is the silent default this module exists to
# remove.
_SIGNATURE = re.compile(r"^([A-G])([#b]?)(m?)$")
# L019/L026: code stays ASCII and produces the glyph from its code point, as the
# catalogue and `decorate_key` spell it.
_SHARP = "\u266f"     # MUSIC SHARP SIGN
_FLAT = "\u266d"      # MUSIC FLAT SIGN
_GLYPH = {"#": _SHARP, "b": _FLAT, "": ""}
_MAJOR, _MINOR = "major", "minor"


@dataclass(frozen=True)
class KeyPlan:
    key: str | None       # engraved: 'D minor', 'E-flat major'; None where none is known
    authority: str        # 'catalogue' | 'midi' | 'none'


def key_from_signature(key_sig: str | None) -> str | None:
    """A mido key-signature name ('Cm', 'Eb', 'F#m') as an engraved key, or None.

    The mode here is the byte's mode FLAG, which is exactly as trustworthy as the byte;
    `KEY_AUTHORITY_MIDI` is what says so. This function's job is to put the weak reading
    in the same spelling as the strong one, not to improve it.
    """
    if not key_sig:
        return None
    found = _SIGNATURE.match(key_sig)
    assert found is not None, (
        f"MIDI key signature {key_sig!r} is not a note name with an optional accidental "
        f"and an optional 'm' (mido writes 'C', 'Eb', 'F#m'). Either the loader's "
        f"vocabulary widened or the byte is corrupt -- read the file, do not default it.")
    tonic, accidental, minor = found.groups()
    return f"{tonic}{_GLYPH[accidental]} {_MINOR if minor else _MAJOR}"


def plan_key(*, from_catalogue: str | None, key_sig: str | None) -> KeyPlan:
    """The movement's key. Catalogue first, MIDI second, withheld third.

    `from_catalogue` is resolved by the caller, because which catalogue key applies to a
    movement is a question about the WORK's shape, not about this movement (see
    `file_plan._catalogue_key`).
    """
    if from_catalogue:
        return KeyPlan(key=from_catalogue, authority=KEY_AUTHORITY_CATALOGUE)
    inferred = key_from_signature(key_sig)
    if inferred is None:
        return KeyPlan(key=None, authority=KEY_AUTHORITY_NONE)
    return KeyPlan(key=inferred, authority=KEY_AUTHORITY_MIDI)
