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

from corpus.tools.canonical.interpret_class import _DANCE
from corpus.tools.canonical.interpret_occasion import _FORMS, form_term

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
