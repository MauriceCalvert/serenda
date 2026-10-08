"""Filename parsing for both source families (POP sections 1b and 2a).

Pure: a filename plus the loaded rules yields a SourceName; nothing here touches the
DB or the disk. The rules are DATA (movement_rules.yaml) and are validated on load --
external data is assumed faulty (CLAUDE.md).

The two families and their traps, each measured 2026-07-28:
  bwv-style   'bwv0846_01.mid'  -- 4-digit + letter is a catalogue VARIANT (818a),
              3-digit + letter is a MOVEMENT letter for the six declared works.
  descriptive 'Well_tempered ... BWV877 - 1.Prelude.mid' -- parenthesised spans are
              CROSS-REFERENCES (8 files mis-key without stripping them), 'BWV772-786'
              is a collection RANGE, and a final segment carrying its own BWV number
              is a collection POSITION, not a movement ordinal (57 files).
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass


from corpus.tools.canonical.canonical_constants import DCML_FILE_PREFIX
from corpus.tools.canonical.foreign_names import foreign_key, foreign_number
from corpus.tools.canonical.ordinal_names import (descriptive_ordinal,
                                                  names_several_movements)

_BWV_FILE = re.compile(r"^bwv(\d+)([a-z]?)(?:_(\d+))?$", re.IGNORECASE)
# A DCML Scarlatti transcription's stem behind its prefix: Kirkpatrick number, ordinal (S7).
_K_FILE = re.compile(r"k(\d{3})_(\d{2})")
_K = "K"
_PARENS = re.compile(r"\([^)]*\)")
# A collection range is written TIGHT ('BWV772-786'); the spaced form 'BWV877 - 1'
# is a work token followed by the " - N." movement separator, and must not be eaten.
_RANGE = re.compile(r"BWV\s?\d+[a-z]?-\d+", re.IGNORECASE)
_ANH = re.compile(r"BWV\s?(?:Anh|App)\.?\s?[\d.-]+", re.IGNORECASE)
_BWV_TOKEN = re.compile(r"BWV\s?(\d+)([a-z]?)", re.IGNORECASE)
_SEGMENT = " - "
_BWV = "BWV"
_LETTER_A = ord("a")
_BWV_STYLE_WIDTH = 4          # 4-digit number: the letter is a variant, not a movement
# '4a.Sarabande', '5b.Minuet 2', '7c.Recitative' -- the filename DOES state a position
# and it is not an integer movement ordinal. POP D3 rules sub-movement letters residue;
# what changes under E10 is that the residue can no longer hide in the unsegmented
# report, because an unsegmented file is now a file with one movement. 53 files.
# The second alternative is a RUN of sub-movement letters standing as the whole segment
# -- BWV 245's '16abcde' and '21abcedf', the St John Passion's five- and six-part
# turba complexes written as one file (#0254). It is anchored to the segment's END rather
# than written `\d+[a-z]+\b`, because the loose form also matches ordinal words like
# '1er Menuet' and would refuse real music; measured over every source path, the tight
# form newly refuses exactly those two files and nothing else.
_SUB_POSITION = re.compile(r"^\s*(\d+[a-z])\b|^\s*(\d+[a-z]{2,})\s*$", re.IGNORECASE)


@dataclass(frozen=True)
class MovementRules:
    letter_series: frozenset[str]
    word_ordinals: tuple[tuple[re.Pattern[str], int], ...]
    multi_movement_titles: tuple[str, ...]
    marker_junk: tuple[re.Pattern[str], ...]
    # Texts that END the encoded work rather than label a movement. Distinct from
    # marker_junk because junk is ignored while a terminator closes the last window and
    # discards everything after it -- see the YAML, and `segment_plan._terminated`.
    marker_terminator: tuple[re.Pattern[str], ...]
    confidence: dict[str, float]
    label_kinds: tuple[str, ...]
    max_label_windows: int


@dataclass(frozen=True)
class SourceName:
    path: str
    catalog: str                 # 'BWV' | 'BWV Anh' | 'Wq' | 'H' | 'F' | '' (D1)
    number: str                  # catalogue number without variant letter ('846')
    letter: str                  # variant letter, '' when none ('a' of '846a')
    ordinal: int | None          # movement ordinal claimed by the filename
    authority: str               # 'filename' | 'catalogue' | '' when unidentified
    confidence: float
    title: str                   # the movement/work title text the name carries
    shift_group: str             # works whose _00 forces a +1 shift share this key
    span: str = ""               # a BWV RANGE and no work key: the file spans works (E4)
    sub_position: str = ""       # a SUB-movement letter ('4a.Sarabande') -- POP D3
    # The segment names SEVERAL movements ('30.Aria ...; 31.Recitative ...'). Carried
    # rather than left as a silent "no ordinal" (#0254): the file states positions 30 AND
    # 31, and `tMovement.ordinal` holds one integer, so the loader must refuse it exactly
    # as it refuses a sub-movement letter. Before this it fell through to `single` at
    # ordinal 1, making ordinal 1 a dumping ground that collides with the real movement 1.
    multi_position: str = ""



def parse_source_name(path: str, *, rules: MovementRules) -> SourceName:
    """Parse one source path into its work key and movement claim.

    A DCML score's transcription (`dcml_bwv0806_01.mid`, `dcml_k096_01.mid`) names its identity
    behind its family prefix: the prefix marks the FAMILY (`load_pass._family`), the rest is a
    bwv-style name or a Kirkpatrick one (dcml_programme.md S7), and it must be one of the two --
    the converter writes nothing else. Only a DCML name may claim the K catalogue."""
    stem = os.path.splitext(os.path.basename(path))[0]
    if stem.startswith(DCML_FILE_PREFIX):
        stem = stem[len(DCML_FILE_PREFIX):]
        kirkpatrick = _K_FILE.fullmatch(stem)
        if kirkpatrick is not None:
            return SourceName(path=path, catalog=_K, number=str(int(kirkpatrick.group(1))),
                              letter="", ordinal=int(kirkpatrick.group(2)), authority="filename",
                              confidence=rules.confidence["filename_suffix"], title="",
                              shift_group="")
        assert _BWV_FILE.match(stem), (
            f"{path}: a DCML source must be named {DCML_FILE_PREFIX}bwvNNNN_NN.mid or "
            f"{DCML_FILE_PREFIX}kNNN_NN.mid (tools/corpus/dcml_sources.yaml); its identity is not "
            f"readable from {stem!r}")
    bwv = _BWV_FILE.match(stem)
    if bwv is not None:
        return _parse_bwv_style(path=path, stem=stem, match=bwv, rules=rules)
    return _parse_descriptive(path=path, stem=stem, rules=rules)


def _parse_bwv_style(*, path: str, stem: str, match: re.Match[str],
                     rules: MovementRules) -> SourceName:
    number, letter, suffix = match.group(1), match.group(2).lower(), match.group(3)
    if letter and len(number) < _BWV_STYLE_WIDTH and number in rules.letter_series:
        return SourceName(path=path, catalog=_BWV, number=number, letter="",
                          ordinal=ord(letter) - _LETTER_A + 1, authority="filename",
                          confidence=rules.confidence["letter_series"], title="",
                          shift_group="")
    ordinal = int(suffix) if suffix is not None else None
    return SourceName(path=path, catalog=_BWV,
                      number=number.lstrip("0") or "0", letter=letter,
                      ordinal=ordinal, authority="filename" if ordinal is not None
                      else "", confidence=rules.confidence["filename_suffix"],
                      title="", shift_group=stem[:len(stem) - len(suffix or "")]
                      if suffix is not None else "")


def _sub_text(found: re.Match[str]) -> str:
    """The sub-movement position, whichever of `_SUB_POSITION`'s two alternatives fired."""
    return found.group(1) or found.group(2)


def _work_key(stem: str) -> tuple[str, str] | None:
    """Last BWV token outside parentheses, ranges and Anh spans (POP section 1b)."""
    for candidate in (_PARENS.sub(" ", stem), stem):
        cleaned = _ANH.sub(" ", _RANGE.sub(" ", candidate))
        tokens = _BWV_TOKEN.findall(cleaned)
        if tokens:
            number, letter = tokens[-1]
            return number.lstrip("0") or "0", letter.lower()
    return None


def _parse_descriptive(*, path: str, stem: str,
                       rules: MovementRules) -> SourceName:
    tail = stem.split(_SEGMENT)[-1].strip()
    ordinal, authority, confidence = descriptive_ordinal(
        tail=tail, word_ordinals=rules.word_ordinals, confidence=rules.confidence)
    key = _work_key(stem)
    sub = _SUB_POSITION.match(tail) if ordinal is None else None
    multi = tail if ordinal is None and names_several_movements(tail) else ""
    if key is not None:
        number, letter = key
        return SourceName(path=path, catalog=_BWV, number=number, letter=letter,
                          ordinal=ordinal, authority=authority, confidence=confidence,
                          title=tail, shift_group="",
                          sub_position="" if sub is None else _sub_text(sub),
                          multi_position=multi)
    found = foreign_key(stem)
    if found is None:
        # A range is normally a collection PREFIX and is stripped, because the file also
        # names its own work ('BWV772-786 - 3.Invention BWV774'). Where the range is the
        # ONLY BWV evidence there is, the file is an ANTHOLOGY -- it spans every work in
        # the span -- and E4 refuses it by name rather than filing it as unidentified,
        # which would read as "we could not tell what this is".
        span = _RANGE.search(stem)
        return SourceName(path=path, catalog="", number="", letter="", ordinal=None,
                          authority="", confidence=0.0, title=stem, shift_group="",
                          span="" if span is None else span.group(0))
    catalog, number = found
    return SourceName(
        path=path, catalog=catalog,
        number=foreign_number(number=number, tail=tail,
                              has_ordinal=ordinal is not None),
        letter="", ordinal=ordinal, authority=authority, confidence=confidence,
        title=tail, shift_group="")
