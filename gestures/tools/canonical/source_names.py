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

_BWV_FILE = re.compile(r"^bwv(\d+)([a-z]?)(?:_(\d+))?$", re.IGNORECASE)
_PARENS = re.compile(r"\([^)]*\)")
# A collection range is written TIGHT ('BWV772-786'); the spaced form 'BWV877 - 1'
# is a work token followed by the " - N." movement separator, and must not be eaten.
_RANGE = re.compile(r"BWV\s?\d+[a-z]?-\d+", re.IGNORECASE)
_ANH = re.compile(r"BWV\s?(?:Anh|App)\.?\s?[\d.-]+", re.IGNORECASE)
_BWV_TOKEN = re.compile(r"BWV\s?(\d+)([a-z]?)", re.IGNORECASE)
_OWN_BWV = re.compile(r"BWV\s?\d|Anh\.?\s?\d", re.IGNORECASE)
_ORDINAL_HEAD = re.compile(r"^(\d+)\.")
_MULTI_HEAD = re.compile(r"^\d+\..*;\s*\d+\.")   # '1.Sinfonia; 8.Chorus' -- two movements
_MULTI_WORD = re.compile(r";\s*\w+\s+\d")        # 'Contrapunctus 1; Contrapunctus 2'
_SEGMENT = " - "
_LETTER_A = ord("a")
_BWV_STYLE_WIDTH = 4          # 4-digit number: the letter is a variant, not a movement


@dataclass(frozen=True)
class MovementRules:
    letter_series: frozenset[str]
    word_ordinals: tuple[tuple[re.Pattern[str], int], ...]
    multi_movement_titles: tuple[str, ...]
    marker_junk: tuple[re.Pattern[str], ...]
    confidence: dict[str, float]


@dataclass(frozen=True)
class SourceName:
    path: str
    number: str                  # catalogue number without variant letter ('846')
    letter: str                  # variant letter, '' when none ('a' of '846a')
    ordinal: int | None          # movement ordinal claimed by the filename
    authority: str               # 'filename' | 'catalogue' | '' when unidentified
    confidence: float
    title: str                   # the movement/work title text the name carries
    shift_group: str             # works whose _00 forces a +1 shift share this key


def load_movement_rules(path: str) -> MovementRules:
    assert os.path.isfile(path), f"movement rules not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path}: expected a mapping at the top level"
    for key in ("letter_series", "word_ordinals", "multi_movement_titles",
                "marker_junk", "confidence"):
        assert key in raw, f"{path}: missing required key {key!r}"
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
        confidence=conf)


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
        return SourceName(path=path, number=number, letter="",
                          ordinal=ord(letter) - _LETTER_A + 1, authority="filename",
                          confidence=rules.confidence["letter_series"], title="",
                          shift_group="")
    ordinal = int(suffix) if suffix is not None else None
    return SourceName(path=path, number=number.lstrip("0") or "0", letter=letter,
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
    key = _work_key(stem)
    if key is None:
        return SourceName(path=path, number="", letter="", ordinal=None,
                          authority="", confidence=0.0, title=stem, shift_group="")
    number, letter = key
    tail = stem.split(_SEGMENT)[-1].strip()
    ordinal, authority, confidence = _descriptive_ordinal(tail=tail, rules=rules)
    return SourceName(path=path, number=number, letter=letter, ordinal=ordinal,
                      authority=authority, confidence=confidence, title=tail,
                      shift_group="")


def _descriptive_ordinal(*, tail: str,
                         rules: MovementRules) -> tuple[int | None, str, float]:
    """The movement ordinal a descriptive final segment claims, or none.

    The combined-movement guard applies to BOTH branches: a segment naming two
    movements ('1.Sinfonia; 8.Chorus', 'Contrapunctus 1; Contrapunctus 2') is not
    one movement whichever pattern matched it, and a numeric-branch-only guard would
    let the word-ordinal loop claim the first number as if it stood alone.
    """
    if _MULTI_HEAD.match(tail) is not None or _MULTI_WORD.search(tail) is not None:
        return None, "", 0.0
    head = _ORDINAL_HEAD.match(tail)
    if head is not None and _OWN_BWV.search(tail) is None:
        return int(head.group(1)), "filename", rules.confidence["filename_suffix"]
    for pattern, shift in rules.word_ordinals:
        found = pattern.match(tail)
        if found is not None:
            return _word_ordinal(found=found, shift=shift, rules=rules)
    return None, "", 0.0


def _word_ordinal(*, found: re.Match[str], shift: int,
                  rules: MovementRules) -> tuple[int | None, str, float]:
    """A word-ordinal match, refusing a sub-lettered one.

    'Contrapunctus 12a' and 'Contrapunctus 12b' are the two halves of a mirror
    fugue -- two movements. Taking the digits alone would give both ordinal 12 and
    merge them, so a trailing letter means the pattern does not identify the
    movement and the file is reported unsegmented instead.
    """
    if found.re.groups < 2 or not found.group(2):
        return int(found.group(1)) + shift, "filename", rules.confidence["word_ordinal"]
    return None, "", 0.0
