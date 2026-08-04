"""The genre vocabulary is ONE spelling per genre, and ONE home (#0223, then 2026-08-03).

The vocabulary used to live in two Python constants -- `interpret_occasion._FORMS` and
`canonical_constants.WORK_CONTAINERS` -- with a third de-facto copy in `tMovement.genre` that
nothing checked at all. `genre_vocabulary.yaml` is now the single home, `tGenre` materialises
it, and certify invariant 16 gates both columns against it.

The move made the old shape checks STRUCTURAL rather than asserted. `_FORMS` needed
`check_every_canonical_spelling_is_its_own_fixed_point` because a canonical genre and an
alternate spelling shared one dict, so nothing stopped a value being a key. In the YAML they
are separate sections, and the loader REFUSES an overlap -- so the property is enforced where
the data is read and the check here is that the refusal actually fires.

These checks are on the pure vocabulary and the pure functions, so they need no corpus.
"""
from __future__ import annotations

import os
import tempfile

import pytest
import yaml

from corpus.tools.canonical.genre_vocabulary import (VOCABULARY, form_term,
                                                     is_work_container,
                                                     load_genre_vocabulary)
from corpus.tools.canonical.interpret_class import (_DANCE, _FUGUE, _GROUND, _IMIT2,
                                                    _RITORN)
from corpus.tools.canonical.interpret_occasion import occasion

# Every compound work genre `tWork.genre` holds (2026-08-02, `SELECT DISTINCT genre FROM tWork
# WHERE genre LIKE '%-and-%'`), each naming two forms and therefore the work. TEN, and the
# finding that named them listed seven -- `trio-and-fugue` and `ciacona-and-fugue` were missed
# because they carry no PREFERRED movement, so a `vMovement` query does not see them. That is
# the argument against enumerating in the code: this list is the fixture's data, and the rule
# under test matches the connective structurally so an eleventh pair needs no edit.
#
# Two of them also defeat a "more than one known form word" rule: `partita` is spelled
# `partite` in the vocabulary, and `trio` is a container.
_COMPOUND_GENRES = ("prelude-and-fugue", "fantasia-and-fugue", "toccata-and-fugue",
                    "prelude-and-fughetta", "fantasia-and-fughetta", "prelude-and-partita",
                    "allemande-and-courante", "trio-and-fugue", "ciacona-and-fugue",
                    "polonaise-and-menuet")

# The pairs the corpus actually mixes. `duet`/`duetto` and `ciacona`/`chaconne` changed
# CANONICAL SIDE on 2026-08-03: the old table emitted `duetto` and the corpus stores `duet`
# on 7 movements and 4 works, so the map named a spelling nothing used.
_MIXED = (("menuet", "minuet"), ("duet", "duetto"), ("ciacona", "chaconne"),
          ("gigue", "giga"), ("courante", "corrente"), ("fugue", "fuga"))

# Every Tier-2 set that matches an `occasion` value. A member no vocabulary emits cannot fire,
# and #0223 is the whole argument that such a member is not harmless -- it silently absorbs a
# vocabulary split instead of exposing it. `_IMIT2` held `duetto` until the canonical side
# moved, which is this check's own reject case.
_CLASSIFIER_SETS = (("_FUGUE", _FUGUE), ("_IMIT2", _IMIT2), ("_DANCE", _DANCE),
                    ("_GROUND", _GROUND), ("_RITORN", _RITORN))


def _written(tmp: str, **sections: object) -> str:
    path = os.path.join(tmp, "vocabulary.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(sections, handle)
    return path


def check_the_mixed_spelling_pairs_collapse_to_one_genre() -> None:
    """REJECT fixture. Pre-#0223, menuet/minuet resolved to two different values while every
    other pair resolved to one, so this failed on the first pair alone."""
    for left, right in _MIXED:
        assert form_term(left) == form_term(right) is not None, (
            f"{left!r} and {right!r} are two spellings of one genre but resolve to "
            f"{form_term(left)!r} and {form_term(right)!r}; a consumer selecting either "
            f"loses the movements spelled the other way, and the query still succeeds")


def check_no_declared_genre_is_also_an_alternate_spelling() -> None:
    """What the fixed-point check became. `minuet` was a canonical value AND a key until
    #0223, so `occasion` carried two names for one dance; the sections make that
    unrepresentable and the loader refuses it, so this asserts the sections stay disjoint."""
    shadowed = sorted(set(VOCABULARY.spellings) & (VOCABULARY.forms | VOCABULARY.containers))
    assert not shadowed, (
        f"{shadowed} are declared genres AND alternate spellings, so normalising twice can "
        f"differ from normalising once")
    overlap = sorted(VOCABULARY.forms & VOCABULARY.containers)
    assert not overlap, (
        f"{overlap} are both a form and a container, so whether they may sit on a MOVEMENT "
        f"depends on which list is consulted first")


def check_every_alternate_spelling_reaches_a_declared_genre() -> None:
    """A spelling targeting nothing yields a `form_term` value certify then rejects -- the
    vocabulary would disagree with the gate that reads the same file."""
    known = VOCABULARY.forms | VOCABULARY.containers
    stray = sorted(set(VOCABULARY.spellings.values()) - known)
    assert not stray, f"spellings normalise to {stray}, which no list declares"


def check_both_spellings_of_the_menuet_reach_the_same_occasion() -> None:
    """#0223's own repro, as a check: the two titles the corpus actually holds."""
    assert form_term("2.Minuet in G, BWV842") == "menuet"
    assert form_term("3.Menuet in G") == "menuet"


def check_no_classifier_set_holds_an_unreachable_member() -> None:
    """REJECT fixture for the 2026-08-03 move, and it was PROVEN to reject: `_IMIT2` held
    `duetto`, which the new vocabulary never emits because `duet` is now the canonical side.
    Widened from `_DANCE` alone to every set that matches an occasion, because the old check
    could only ever have caught the split in one of the five."""
    emitted = VOCABULARY.forms | VOCABULARY.containers
    for name, members in _CLASSIFIER_SETS:
        unreachable = sorted(members - emitted)
        assert not unreachable, (
            f"interpret_class.{name} holds {unreachable}, which the vocabulary never emits. "
            f"A member that cannot fire is not harmless: it silently absorbs a vocabulary "
            f"split instead of exposing it (#0223)")


def check_the_normalisation_is_case_and_word_insensitive_but_not_loose() -> None:
    """It must find the genre word inside a real title, and must NOT invent one where the
    title names none -- otherwise every guarantee above is vacuous."""
    assert form_term("1.MENUET") == "menuet"
    assert form_term("Praeludium") == "prelude"
    assert form_term("No. 4 in C") is None
    assert form_term("3.Allegro") is None, "a tempo is not a form (operator, 2026-07-30)"


def check_a_compound_work_genre_withholds_rather_than_taking_its_first_half() -> None:
    """REJECT fixture for #0261, and it was PROVEN to reject: pre-fix the container set held
    no compound, so the fallthrough reached `form_term('prelude-and-fugue')`, which takes the
    FIRST genre word -- every one of these returned the pair's first half. 88 movements were
    labelled that way and 51 of them sat at ordinal >= 2.
    """
    for genre in _COMPOUND_GENRES:
        assert is_work_container(genre), (
            f"{genre!r} names two forms, so it names the WORK; reading it as this movement's "
            f"own form takes the pair's first half for both halves (#0261)")
        assert occasion("", genre) is None, (
            f"a movement of a {genre!r} work whose title states no form must withhold, not "
            f"take {form_term(genre)!r} -- the corpus cannot tell which half it is, and "
            f"#0253 measures that the ordinal cannot tell it either")


def check_a_stated_title_still_wins_over_the_container_rule() -> None:
    """MUST-NOT-REJECT fixture. A fix that blanks the whole compound family fails here. This
    is also the half the container rule alone did NOT deliver: `Fuge` is the German spelling
    and was absent from the old table, so 16 movements stated their form and were heard to
    state nothing."""
    assert form_term("Fuge") == "fugue"
    assert occasion("Fuge", "prelude-and-fugue") == "fugue"
    assert occasion("1.Prelude", "prelude-and-fugue") == "prelude"


def check_a_single_word_non_container_genre_still_propagates() -> None:
    """MUST-NOT-REJECT fixture. A fix that stops propagating the work genre, or that treats
    every hyphen as a container, fails here -- the connective is the signal, not the
    punctuation, so a one-form hyphenated genre would still reach its movement."""
    assert occasion("", "toccata") == "toccata"
    assert occasion("", "invention") == "invention"
    assert not is_work_container("chorale-prelude")
    assert not is_work_container("mass-movement")


def check_the_multi_movement_single_words_are_containers() -> None:
    """A movement of a concerto is an Allegro and a movement of a variation set is one
    variation; neither IS the work's genre. `variation` joined at #0261 and is the one the
    2026-08-03 ruling then acted on -- it was still sitting on 10 movements of BWV 989."""
    for genre in ("concerto", "variation", "suite", "cantata", "sonata", "trio"):
        assert is_work_container(genre), f"{genre!r} is a multi-movement container"
        assert occasion("", genre) is None


def check_the_loader_refuses_a_genre_declared_twice() -> None:
    """REJECT fixture: a genre in both sections makes "may this sit on a movement" depend on
    read order, which is the ambiguity the two sections exist to remove."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _written(tmp, containers=["sonata", "fugue"], forms=["fugue"],
                        spellings={"fuga": "fugue"})
        with pytest.raises(AssertionError, match="both `containers` and `forms`"):
            load_genre_vocabulary(path)


def check_the_loader_refuses_a_spelling_that_targets_nothing() -> None:
    """REJECT fixture: `form_term` would emit a genre certify has never heard of."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _written(tmp, containers=["sonata"], forms=["fugue"],
                        spellings={"giga": "gigue"})
        with pytest.raises(AssertionError, match="no list declares"):
            load_genre_vocabulary(path)


def check_the_loader_refuses_a_spelling_that_shadows_a_genre() -> None:
    """REJECT fixture, and it is #0223 itself: `minuet` was a declared value AND a key."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _written(tmp, containers=["sonata"], forms=["menuet"],
                        spellings={"menuet": "menuet"})
        with pytest.raises(AssertionError, match="alternate spellings"):
            load_genre_vocabulary(path)


def check_the_loader_refuses_a_compound_in_either_list() -> None:
    """REJECT fixture: enumerating compounds is what #0261 refused, and a compound row would
    let one slip past the part-by-part gate whole."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _written(tmp, containers=["prelude-and-fugue"], forms=["fugue"],
                        spellings={"fuga": "fugue"})
        with pytest.raises(AssertionError, match="name two forms"):
            load_genre_vocabulary(path)
