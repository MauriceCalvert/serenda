"""The genre vocabulary, read from genre_vocabulary.yaml (A003 -- the vocabulary is data).

This module replaces two Python constants that named the same vocabulary and were kept in
agreement by nothing: `canonical_constants.WORK_CONTAINERS` and `interpret_occasion._FORMS`.
A third copy -- the set of strings actually sitting in `tMovement.genre` -- was enforced by
nothing at all, because `certify_fields` declared the column with no domain. `tGenre` is this
file materialised into the DB and `certify_genre` is the gate that ties the column to it, so
an invented genre is now a certify failure rather than a 39th value nobody notices.

The YAML is PACKAGE-OWNED and loaded once at import, exactly as the old constants were
evaluated once at import. It is the vocabulary of the code, not operator input, so a fault in
it is a broken build rather than a bad run -- every predicate below would otherwise have to
carry a "what if the table is missing" branch, and a fallback is a sin.

Two questions are asked of a genre and they are NOT the same question:

  * `is_work_container` -- does this name the WORK rather than one movement's form? Compounds
    are matched STRUCTURALLY on the connective rather than enumerated (#0261).
  * `form_term` -- does this TEXT contain a form word, under any accepted spelling? A title
    reads outer-to-inner, so the FIRST one wins.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

import yaml

# A genre naming TWO forms names the work: 'prelude-and-fugue' is a container exactly as
# 'suite' is. Matched STRUCTURALLY rather than enumerated (#0261) -- `tWork.genre` holds ten
# such pairs today and the finding that named them listed seven, which is the whole argument
# against an enumeration. A hyphen alone is not the signal: 'chorale-prelude' and
# 'mass-movement' each name ONE form and must still propagate, so the connective is matched,
# not the punctuation.
COMPOUND_CONNECTIVE = "-and-"

_VOCABULARY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "genre_vocabulary.yaml")
# Whole words of three letters or more. Two-letter words carry no form name and matching them
# would let 'in', 'no' and 'la' reach the table.
_WORD = re.compile(r"[A-Za-z]{3,}")
_SECTIONS = ("containers", "forms", "spellings")


@dataclass(frozen=True)
class GenreVocabulary:
    containers: frozenset[str]      # legal on tWork.genre only
    forms: frozenset[str]           # legal at either level
    spellings: dict[str, str]       # alternate spelling -> canonical genre

    @property
    def genres(self) -> tuple[str, ...]:
        """Every atomic genre, sorted -- the tGenre roster."""
        return tuple(sorted(self.containers | self.forms))

    def canonical(self, word: str) -> str | None:
        """The canonical genre ``word`` names, or None where it names none."""
        lowered = word.lower()
        if lowered in self.forms or lowered in self.containers:
            return lowered
        return self.spellings.get(lowered)


def load_genre_vocabulary(path: str) -> GenreVocabulary:
    assert os.path.isfile(path), f"genre vocabulary not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and set(_SECTIONS) <= set(raw), (
        f"{path}: expected a mapping with {list(_SECTIONS)} keys, got "
        f"{sorted(raw) if isinstance(raw, dict) else type(raw).__name__}")
    containers = _roster(raw["containers"], path=path, section="containers")
    forms = _roster(raw["forms"], path=path, section="forms")
    spellings = _spellings(raw["spellings"], path=path)
    both = sorted(containers & forms)
    assert not both, (
        f"{path}: {both} appear in both `containers` and `forms`. The two lists answer one "
        f"question -- may this genre sit on a MOVEMENT -- so a genre in both makes the "
        f"answer depend on which list is read first.")
    known = containers | forms
    claimed = sorted(set(spellings.values()) - known)
    assert not claimed, (
        f"{path}: spellings normalise to {claimed}, which no list declares. A spelling must "
        f"target a genre that exists, or `form_term` yields a value certify then rejects.")
    shadowed = sorted(set(spellings) & known)
    assert not shadowed, (
        f"{path}: {shadowed} are declared genres AND alternate spellings. `minuet` was "
        f"exactly this until #0223 -- it mapped to itself, so `occasion` carried two "
        f"spellings of the menuet and a consumer selecting one silently lost the other.")
    compound = sorted(g for g in known if COMPOUND_CONNECTIVE in g)
    assert not compound, (
        f"{path}: {compound} contain {COMPOUND_CONNECTIVE!r}, so they name two forms. "
        f"Compounds are matched structurally and gated part-by-part; enumerating them is "
        f"what #0261 refused.")
    return GenreVocabulary(containers=containers, forms=forms, spellings=spellings)


def _roster(raw: object, *, path: str, section: str) -> frozenset[str]:
    assert isinstance(raw, list) and raw, (
        f"{path}: `{section}` must be a non-empty list, got {type(raw).__name__}")
    values = [str(v).strip().lower() for v in raw]
    blank = [i for i, v in enumerate(values) if not v]
    assert not blank, f"{path}: `{section}` holds an empty genre at index {blank}"
    duplicates = sorted({v for v in values if values.count(v) > 1})
    assert not duplicates, f"{path}: `{section}` repeats {duplicates}"
    return frozenset(values)


def _spellings(raw: object, *, path: str) -> dict[str, str]:
    assert isinstance(raw, dict) and raw, (
        f"{path}: `spellings` must be a non-empty mapping, got {type(raw).__name__}")
    out = {str(k).strip().lower(): str(v).strip().lower() for k, v in raw.items()}
    blank = sorted(k for k, v in out.items() if not k or not v)
    assert not blank, f"{path}: `spellings` holds an empty spelling or target at {blank}"
    return out


VOCABULARY: GenreVocabulary = load_genre_vocabulary(_VOCABULARY_PATH)


def is_work_container(work_genre: str) -> bool:
    """True where the genre names the WORK rather than one movement's own form."""
    genre = work_genre.lower()
    if COMPOUND_CONNECTIVE in genre:
        return True
    return genre in VOCABULARY.containers


def compound_parts(genre: str) -> tuple[str, ...]:
    """The atomic genres a compound names, or the genre itself where it names one."""
    return tuple(part for part in genre.lower().split(COMPOUND_CONNECTIVE) if part)


def form_term(text: str) -> str | None:
    """The first known form word in ``text``, or None. Case-insensitive, whole words only.

    First rather than last: a title reads outer-to-inner ('Prelude and Fugue No.1' names the
    pair), and where a movement title names two forms the corpus has already split them into
    two movements, each titled with its own ('1.Prelude', '2.Fugue').

    CONTAINERS resolve here too, and deliberately: this answers "what word does this text
    name", which is Tier 2's question, not "may this sit on a movement", which is certify's.
    A title reading 'Italian Concerto' names the concerto, and `interpret_class._RITORN`
    matches it; dropping containers here would silently kill that branch. The movement-genre
    restriction is enforced where the column is WRITTEN, not here.
    """
    for word in _WORD.findall(text):
        genre = VOCABULARY.canonical(word)
        if genre is not None:
            return genre
    return None
