"""The occasion vocabulary is ONE spelling per form (#0223).

`_FORMS` exists so the classifier's sets match against a single vocabulary, and its own
comment says both spellings of each mixed pair are listed as keys with one of them as the
value. Every pair obeyed that except the first: `minuet` mapped to itself, so `occasion`
carried two names for one dance. Nothing downstream broke -- `interpret_class._DANCE`
happened to list both -- which is precisely why the split survived, and why the first
consumer to follow the docstring and select `occasion = 'menuet'` silently lost a movement
with the query succeeding.

These checks are on the pure table and the pure functions, so they need no corpus.
`check_the_mixed_spelling_pairs_collapse_to_one_value` is the REJECT fixture, and it was
PROVEN to reject: replayed against the pre-fix table it fails on the very first pair,
because `_FORMS['menuet']` was `'menuet'` and `_FORMS['minuet']` was `'minuet'`.

**The DB still disagrees until a rebuild.** `occasion` is written by the interpret pass, so
the installed `canonical.db` keeps `minuet` for one movement until
`tools\\corpus\\build_canonical.cmd` (or the interpret CLI) runs over it from the main
checkout. `INTERPRET_VERSION` is bumped to 2.2.0 so `run_date`/version marks the move, which
is what that field is for. Measured on the installed corpus 2026-07-31: `menuet` 28, `minuet` 1, so the delta is
28 -> 29 and 1 -> 0.
"""
from __future__ import annotations

from corpus.tools.canonical.canonical_constants import is_work_container
from corpus.tools.canonical.interpret_class import _DANCE
from corpus.tools.canonical.interpret_occasion import _FORMS, form_term, occasion

# Every compound work genre `tWork.genre` holds (2026-08-02, `SELECT DISTINCT genre FROM tWork
# WHERE genre LIKE '%-and-%'`), each naming two forms and therefore the work. NINE, and the
# finding that named them listed seven -- `trio-and-fugue` and `ciacona-and-fugue` were missed
# because they carry no PREFERRED movement, so a `vMovement` query does not see them. That is
# the argument against enumerating in the code: this list is the fixture's data, and the rule
# under test matches the connective structurally so a tenth pair needs no edit.
#
# Two of the nine also defeat a "more than one known form word" rule: `partita` is not in
# `_FORMS` (the table spells it `partite`) and neither is `trio`.
_COMPOUND_GENRES = ("prelude-and-fugue", "fantasia-and-fugue", "toccata-and-fugue",
                    "prelude-and-fughetta", "fantasia-and-fughetta", "prelude-and-partita",
                    "allemande-and-courante", "trio-and-fugue", "ciacona-and-fugue")

# The pairs the corpus actually mixes, as the table's own comment names them.
_MIXED = (("menuet", "minuet"), ("duet", "duetto"), ("ciacona", "chaconne"),
          ("gigue", "giga"), ("courante", "corrente"), ("fugue", "fuga"))


def check_the_mixed_spelling_pairs_collapse_to_one_value() -> None:
    """REJECT fixture. Pre-fix, menuet/minuet mapped to two different values while every
    other pair mapped to one, so this failed on the first pair alone."""
    for left, right in _MIXED:
        assert _FORMS[left] == _FORMS[right], (
            f"{left!r} and {right!r} are two spellings of one form but map to "
            f"{_FORMS[left]!r} and {_FORMS[right]!r}; a consumer selecting either loses "
            f"the movements spelled the other way, and the query still succeeds")


def check_every_canonical_spelling_is_its_own_fixed_point() -> None:
    """The invariant that makes the table's contract checkable rather than stated: every
    VALUE is also a KEY, and maps to itself. A value that is not a fixed point would mean
    normalising twice gave a different answer than normalising once."""
    for canonical in set(_FORMS.values()):
        assert canonical in _FORMS, (
            f"{canonical!r} is a canonical value but not a key, so it cannot be matched "
            f"when it appears in a title")
        assert _FORMS[canonical] == canonical, (
            f"{canonical!r} normalises to {_FORMS[canonical]!r}, so the table is not "
            f"idempotent")


def check_both_spellings_of_the_menuet_reach_the_same_occasion() -> None:
    """The finding's own repro, as a check: the two titles the corpus actually holds."""
    assert form_term("2.Minuet in G, BWV842") == "menuet"
    assert form_term("3.Menuet in G") == "menuet"


def check_the_dance_set_holds_no_unreachable_member() -> None:
    """Guards REINTRODUCTION, and is honestly not a reject fixture for the original defect:
    pre-fix, `minuet` was itself a `_FORMS` value, so this difference was empty and this
    check passed. It fires the moment someone re-adds a spelling to `_DANCE` without
    `_FORMS` emitting it -- which is the shape that let #0223 hide, since Tier 2 matching
    both spellings is exactly why nothing downstream ever broke."""
    unreachable = sorted(_DANCE - set(_FORMS.values()))
    assert not unreachable, (
        f"interpret_class._DANCE holds {unreachable}, which interpret_occasion._FORMS "
        f"never emits. A member that cannot fire is not harmless: it silently absorbs a "
        f"vocabulary split instead of exposing it (#0223)")


def check_the_normalisation_is_case_and_word_insensitive_but_not_loose() -> None:
    """It must find the form word inside a real title, and must NOT invent one where the
    title names no form -- otherwise the fixed-point guarantee above is vacuous."""
    assert form_term("1.MENUET") == "menuet"
    assert form_term("Praeludium") == "prelude"
    assert form_term("No. 4 in C") is None


def check_a_compound_work_genre_withholds_rather_than_taking_its_first_half() -> None:
    """REJECT fixture for #0261, and it was PROVEN to reject: pre-fix `_CONTAINERS` held no
    compound, so the fallthrough reached `form_term('prelude-and-fugue')`, which takes the
    FIRST form word -- every one of these returned the pair's first half. 88 movements were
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
    and was absent from `_FORMS`, so these 16 movements stated their form and were heard to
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


def check_the_multi_movement_single_words_are_containers() -> None:
    """`concerto` and `variation` joined `_CONTAINERS` at #0261. A movement of a concerto is
    an Allegro and a movement of a variation set is one variation; neither IS the work's
    genre, and #0252 rule 2 is about to make this set decide the addressable column."""
    for genre in ("concerto", "variation", "suite", "cantata"):
        assert is_work_container(genre), f"{genre!r} is a multi-movement container"
        assert occasion("", genre) is None
