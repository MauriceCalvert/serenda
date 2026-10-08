"""DCML harmony-standard key arithmetic: a global key name and a local-key numeral to a tonic.

The DCML annotation standard (github.com/DCMLab/standards, version 2.3.0 in the suites corpus)
states every local key as a Roman numeral RELATIVE TO THE GLOBAL KEY, and every chord's `root` and
`bass_note` as a count of fifths RELATIVE TO THE LOCAL TONIC. So an absolute pitch class is two
steps away from what the TSV holds, and this module is the one place both steps are taken
(`dcml_agreement_cli` and its tests read through it, never re-derive it).

Two conventions of the standard bind here and are easy to get wrong:

  * IN MINOR the numerals count the NATURAL minor scale: in c minor `VI` is A-flat and `VII` is
    B-flat; the leading-tone degree is spelled `#vii`. A numeral's case gives the mode of the key it
    names (`V` a major key, `v` a minor one), never the mode of the key it is read in.
  * A local key may be applied (`VII/vi`): it is read right to left, each numeral relative to the
    key the numeral to its right names.

Code stays ASCII (L026): `b` and `#` are the standard's own accidental spellings.
"""
from __future__ import annotations

from common.domain_model_parts import PITCH_CLASSES
from corpus.tools.canonical.decorate_music import name_to_pc

# Scale degree -> fifths above the tonic, on the major and the natural-minor scale.
_MAJOR_FIFTHS: dict[str, int] = {"I": 0, "II": 2, "III": 4, "IV": -1, "V": 1, "VI": 3, "VII": 5}
_MINOR_FIFTHS: dict[str, int] = {"I": 0, "II": 2, "III": -3, "IV": -1, "V": 1, "VI": -4, "VII": -2}
_ACCIDENTAL_FIFTHS: dict[str, int] = {"b": -7, "#": 7}
_SEMITONES_PER_FIFTH = 7

Key = tuple[int, bool]          # (tonic pitch class 0-11, is_minor)


def global_key(name: str) -> Key:
    """`A` -> (9, False), `c#` -> (1, True), `Eb` -> (3, False): lower case names a minor key."""
    assert name and name[0].isalpha(), f"DCML global key {name!r}: expected a note name like A, c#, Eb"
    return name_to_pc(name[0].upper() + name[1:]), name[0].islower()


def fifths_to_pc(tonic: int, fifths: int) -> int:
    """The pitch class `fifths` fifths above `tonic` (DCML `root`, `bass_note` and `chord_tones`)."""
    return (tonic + _SEMITONES_PER_FIFTH * fifths) % PITCH_CLASSES


def pc_up(frm: int, to: int) -> int:
    """Semitones UP from pitch class `frm` to pitch class `to`, 0-11."""
    return (to - frm) % PITCH_CLASSES


def local_key(globalkey: str, localkey: str) -> Key:
    """The absolute local key a DCML `localkey` numeral names inside `globalkey`."""
    key = global_key(globalkey)
    assert localkey, f"empty DCML localkey in global key {globalkey!r}"
    for numeral in reversed(localkey.split("/")):
        key = _apply(numeral, key)
    return key


def _apply(numeral: str, key: Key) -> Key:
    """One numeral read inside `key`: the key it names."""
    tonic, minor = key
    stripped = numeral.lstrip("b#")
    accidentals = numeral[:len(numeral) - len(stripped)]
    degree = stripped.upper()
    table = _MINOR_FIFTHS if minor else _MAJOR_FIFTHS
    assert degree in table and stripped in (degree, degree.lower()), (
        f"DCML key numeral {numeral!r}: expected I-VII or i-vii, upper or lower case throughout, "
        f"after any b/# accidentals")
    fifths = table[degree] + sum(_ACCIDENTAL_FIFTHS[a] for a in accidentals)
    return fifths_to_pc(tonic, fifths), stripped.islower()
