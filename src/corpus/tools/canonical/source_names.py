"""Filename parsing for both source families (population design S1b / S2a).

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

import yaml

from corpus.tools.canonical.foreign_names import foreign_key, foreign_number
from corpus.tools.canonical.ordinal_names import descriptive_ordinal

_BWV_FILE = re.compile(r"^bwv(\d+)([a-z]?)(?:_(\d+))?$", re.IGNORECASE)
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
_SUB_POSITION = re.compile(r"^\s*(\d+[a-z])\b", re.IGNORECASE)


@dataclass(frozen=True)
class MovementRules:
    letter_series: frozenset[str]
    word_ordinals: tuple[tuple[re.Pattern[str], int], ...]
    multi_movement_titles: tuple[str, ...]
    marker_junk: tuple[re.Pattern[str], ...]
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


def load_movement_rules(path: str) -> MovementRules:
    assert os.path.isfile(path), f"movement rules not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path}: expected a mapping at the top level"
    for key in ("letter_series", "word_ordinals", "multi_movement_titles",
                "marker_junk", "confidence", "label_kinds", "max_label_windows"):
        assert key in raw, f"{path}: missing required key {key!r}"
    kinds = tuple(str(k) for k in raw["label_kinds"])
    assert kinds, f"{path}: label_kinds must name at least one tEvent kind"
    cap = int(raw["max_label_windows"])
    assert cap > 1, f"{path}: max_label_windows must exceed 1, got {cap}"
    words = tuple((re.compile(str(w["pattern"])), int(w["shift"]))
                  for w in raw["word_ordinals"])
    conf = {str(k): float(v) for k, v in raw["confidence"].items()}
    for name in ("filename_suffix", "letter_series", "word_ordinal",
                 "single_movement", "midi_marker"):
        assert name in conf, f"{path}: confidence.{name} is required"
        assert 0.0 < conf[name] <= 1.0, f"{path}: confidence.{name} must be in (0, 1]"
    return MovementRules(
        letter_series=frozenset(str(s) for s in raw["letter_series"]),
        word_ordinals=words,
        multi_movement_titles=tuple(str(t) for t in raw["multi_movement_titles"]),
        marker_junk=tuple(re.compile(str(p)) for p in raw["marker_junk"]),
        confidence=conf, label_kinds=kinds, max_label_windows=cap)


def parse_source_name(path: str, *, rules: MovementRules) -> SourceName:
    """Parse one source path into its work key and movement claim."""
    stem = os.path.splitext(os.path.basename(path))[0]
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


def _work_key(stem: str) -> tuple[str, str] | None:
    """Last BWV token outside parentheses, ranges and Anh spans (design S1b)."""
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
    if key is not None:
        number, letter = key
        return SourceName(path=path, catalog=_BWV, number=number, letter=letter,
                          ordinal=ordinal, authority=authority, confidence=confidence,
                          title=tail, shift_group="",
                          sub_position="" if sub is None else sub.group(1))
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
