"""The fixed-root laws (#0527): root sets in pitch classes, the final approach, and `legal_after`.

`planner.fixed_roots` is the one statement of what a bar SOUNDS for the walk's literal-repeat law and of
what the final prep's V/V lets stand before it. Every check ships the construction it must reject (E007):
a raise-blind root reading, a member-blind approach, and each `legal_after` refusal paired with the
nearest run it must admit, so no refusal can pass by refusing everything.
"""
from __future__ import annotations

from collections.abc import Callable

from planner.fixed_roots import (
    Approach,
    FixedRoot,
    approach_admits,
    final_approach,
    legal_after,
    root_set,
)
from theory.grid_harmony import natural_scale_pcs

_PCS: int = 12
_SEMITONE: int = 1
_D, _E, _F, _G, _G_SHARP, _B = 2, 4, 5, 7, 8, 11
_DEGREES: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)
_MAJOR_KEYS: tuple[str, ...] = ("C", "G", "D", "A", "E", "F", "A#")
_MINOR_KEYS: tuple[str, ...] = ("Am", "Em", "Bm", "F#m", "Dm", "Gm", "Cm")
# Minor degrees whose root the #0360 quality draw may raise: melodic minor's 6, harmonic minor's 7.
_RAISED_MINOR_DEGREES: frozenset[int] = frozenset({6, 7})
# The one-root-per-bar cap of the device-schedule body (operator 2026-08-16) and the shared default.
_CAP_ONE: int = 1
_CAP_TWO: int = 2
_TONIC, _SUPERTONIC, _MEDIANT, _SUBDOMINANT, _DOMINANT, _SUBMEDIANT, _LEADING = _DEGREES


def _natural(*, key: str, degree: int) -> int:
    """The natural-scale pitch class of *degree* in *key*."""
    return natural_scale_pcs(key=key)[degree - 1]


def _raised(pc: int) -> int:
    """The pitch class a semitone above *pc*."""
    return (pc + _SEMITONE) % _PCS


def _raise_blind(*, key: str, degree: int) -> frozenset[int]:
    """The reading `root_set` replaces: the natural pc alone, blind to the raise the quality draw makes
    after the walk. The must-reject for the raised-minor checks."""
    return frozenset({_natural(key=key, degree=degree)})


def _reads_every_raise(reading: Callable[..., frozenset[int]]) -> bool:
    """Whether *reading* (key, degree -> root set) carries the raised pc on every minor 6 and 7."""
    return all(_raised(_natural(key=key, degree=d)) in reading(key=key, degree=d)
               for key in _MINOR_KEYS for d in _RAISED_MINOR_DEGREES)


def _in_c(degree: int) -> frozenset[int]:
    """The root set of *degree* in C major, as the walk's history holds it."""
    return root_set(key="C", degree=degree)


def check_root_set_never_raises_a_major_degree() -> None:
    """Major has one scale form, so no quality on any degree is unstatable on its natural root: every
    root set is the natural pc alone. REJECTS a reading that widens a major degree by the minor raise."""
    for key in _MAJOR_KEYS:
        for degree in _DEGREES:
            got: frozenset[int] = root_set(key=key, degree=degree)
            assert got == frozenset({_natural(key=key, degree=degree)}), (
                f"{key} degree {degree}: root set {sorted(got)}, expected its natural pc alone")


def check_root_set_raises_minor_six_and_seven_only() -> None:
    """In minor the melodic 6 and harmonic 7 are rooted a semitone up where the draw takes them (#0360),
    so their root sets carry both pcs; every other minor degree is its natural pc alone."""
    for key in _MINOR_KEYS:
        for degree in _DEGREES:
            natural: int = _natural(key=key, degree=degree)
            expected: frozenset[int] = (frozenset({natural, _raised(natural)})
                                        if degree in _RAISED_MINOR_DEGREES else frozenset({natural}))
            got: frozenset[int] = root_set(key=key, degree=degree)
            assert got == expected, f"{key} degree {degree}: root set {sorted(got)}, expected {sorted(expected)}"


def check_a_raise_blind_reading_is_rejected() -> None:
    """The must-reject for the raised-minor check, as a predicate both readings are put to: `root_set`
    carries every raise, the natural-only reading carries none. And what the blindness costs: A minor's
    vii (G# once raised) and E major's iii (G#) share a sounding root the raise-blind reading calls two."""
    assert _reads_every_raise(root_set), "root_set dropped a minor 6/7 raise"
    assert not _reads_every_raise(_raise_blind), "the raise-blind fixture must be rejected"
    vii_in_a_minor: tuple[str, int] = ("Am", _LEADING)
    iii_in_e: tuple[str, int] = ("E", _MEDIANT)
    assert not (_raise_blind(key=vii_in_a_minor[0], degree=vii_in_a_minor[1])
                & _raise_blind(key=iii_in_e[0], degree=iii_in_e[1])), "the fixture must look disjoint when blind"
    assert (root_set(key=vii_in_a_minor[0], degree=vii_in_a_minor[1])
            & root_set(key=iii_in_e[0], degree=iii_in_e[1])) == frozenset({_G_SHARP}), (
        "Am vii and E iii both sound G#; root_set must see the shared root")


def check_the_final_approach_in_c_major() -> None:
    """The bar before C's final V/V may not be rooted on D (the V/V's own root), G (V) or B (vii), nor hold
    F, the natural of the F# the V/V raises (the cross-relation)."""
    assert final_approach(home="C") == Approach(
        roots=frozenset({_D, _G, _B}), members=frozenset({_F})), final_approach(home="C")


def check_the_final_approach_in_a_minor() -> None:
    """The bar before A minor's final V/V (B-D#-F#) may not be rooted on B, E or G, nor hold D or F."""
    assert final_approach(home="Am") == Approach(
        roots=frozenset({_B, _E, _G}), members=frozenset({_D, _F})), final_approach(home="Am")


def _admitted(*, key: str) -> frozenset[int]:
    """The degrees of *key* its own final approach admits before the V/V."""
    approach: Approach = final_approach(home=key)
    return frozenset(d for d in _DEGREES if approach_admits(approach=approach, key=key, degree=d))


def check_approach_admits_i_iii_vi_in_c_major() -> None:
    """Bach's approaches, less the V/V's root, V and vii, less any chord holding F: I, iii and vi. ii, IV,
    V and vii are refused."""
    assert _admitted(key="C") == frozenset({_TONIC, _MEDIANT, _SUBMEDIANT}), sorted(_admitted(key="C"))


def check_approach_admits_i_and_iii_in_a_minor() -> None:
    """In A minor only i and III survive: ii (B), v (E) and VII (G, or G# raised) by root, iv (D-F-A) and
    VI (F-A-C) by the members D and F."""
    assert _admitted(key="Am") == frozenset({_TONIC, _MEDIANT}), sorted(_admitted(key="Am"))


def check_the_member_law_is_not_vacuous() -> None:
    """The must-reject for the two admit checks: IV in C and iv, VI in A minor are refused by their
    MEMBERS alone -- their roots are not approach roots -- so a member-blind approach admits them."""
    for home, degrees in (("C", (_SUBDOMINANT,)), ("Am", (_SUBDOMINANT, _SUBMEDIANT))):
        approach: Approach = final_approach(home=home)
        blind: Approach = Approach(roots=approach.roots, members=frozenset())
        for degree in degrees:
            assert not root_set(key=home, degree=degree) & approach.roots, (home, degree)
            assert not approach_admits(approach=approach, key=home, degree=degree), (home, degree)
            assert approach_admits(approach=blind, key=home, degree=degree), (
                f"{home} degree {degree}: a member-blind approach must admit it, or the member law is untested")


def check_a_hold_is_not_counted() -> None:
    """The gather's second V7 is an authored hold: the run law does not count it, so V7 V7(held) I is
    legal at cap 1. REJECTS the same run with the hold unmarked."""
    held: list[FixedRoot] = [FixedRoot(key="C", degree=_DOMINANT),
                             FixedRoot(key="C", degree=_DOMINANT, hold=True), FixedRoot(key="C", degree=_TONIC)]
    unmarked: list[FixedRoot] = [FixedRoot(key="C", degree=_DOMINANT),
                                 FixedRoot(key="C", degree=_DOMINANT), FixedRoot(key="C", degree=_TONIC)]
    assert legal_after(history=[_in_c(_MEDIANT)], run=held, max_root_run=_CAP_ONE)
    assert not legal_after(history=[_in_c(_MEDIANT)], run=unmarked, max_root_run=_CAP_ONE)


def check_a_hold_that_repeats_nothing_is_an_ordinary_bar() -> None:
    """A hold is exempt only where it repeats the bar before; otherwise it is counted like any bar, so it
    can still turn an alternation a third time. Paired with the same hold after a bar it DOES repeat,
    which is admitted even at cap 1."""
    alternating: list[frozenset[int]] = [_in_c(_TONIC), _in_c(_DOMINANT), _in_c(_TONIC), _in_c(_DOMINANT)]
    hold: list[FixedRoot] = [FixedRoot(key="C", degree=_TONIC, hold=True)]
    assert not legal_after(history=alternating, run=hold, max_root_run=_CAP_TWO)
    assert legal_after(history=[_in_c(_MEDIANT), _in_c(_TONIC)], run=hold, max_root_run=_CAP_ONE)


def check_an_approach_violation_is_refused() -> None:
    """A run whose bar before the approach-guarded V/V sounds V (or a chord holding F) is refused, in the
    home key or across a seam (G major's I is home V). Non-vacuous: I before the same V/V is admitted."""
    guarded: FixedRoot = FixedRoot(key="C", degree=_SUPERTONIC, approach=final_approach(home="C"))
    for before in (FixedRoot(key="C", degree=_DOMINANT), FixedRoot(key="C", degree=_SUBDOMINANT),
                   FixedRoot(key="G", degree=_TONIC)):
        assert not legal_after(history=(), run=[before, guarded], max_root_run=_CAP_ONE), before
    assert legal_after(history=(), run=[FixedRoot(key="C", degree=_TONIC), guarded], max_root_run=_CAP_ONE)


def check_a_repeated_root_is_refused() -> None:
    """A second bar on one root is refused at cap 1 -- inside the run, after the history, and across a
    key seam in pitch classes (D major's I then G major's V both sound D). Non-vacuous: the same history
    admits the same run at cap 2, and D major's I admits G major's I after it."""
    assert not legal_after(history=[_in_c(_DOMINANT)], run=[FixedRoot(key="C", degree=_DOMINANT)],
                           max_root_run=_CAP_ONE)
    assert legal_after(history=[_in_c(_DOMINANT)], run=[FixedRoot(key="C", degree=_DOMINANT)],
                       max_root_run=_CAP_TWO)
    assert not legal_after(history=(), run=[FixedRoot(key="C", degree=_MEDIANT),
                                            FixedRoot(key="C", degree=_MEDIANT)], max_root_run=_CAP_ONE)
    assert not legal_after(history=[root_set(key="D", degree=_TONIC)], run=[FixedRoot(key="G", degree=_DOMINANT)],
                           max_root_run=_CAP_ONE)
    assert legal_after(history=[root_set(key="D", degree=_TONIC)], run=[FixedRoot(key="G", degree=_TONIC)],
                       max_root_run=_CAP_ONE)


def check_an_alternation_turned_thrice_is_refused() -> None:
    """A-B-A-B-A is refused whatever the run cap; A-B-A-B (twice) and A-B-A-B-C are not."""
    twice: list[frozenset[int]] = [_in_c(_TONIC), _in_c(_DOMINANT), _in_c(_TONIC)]
    four: list[frozenset[int]] = [*twice, _in_c(_DOMINANT)]
    assert legal_after(history=twice, run=[FixedRoot(key="C", degree=_DOMINANT)], max_root_run=_CAP_TWO)
    assert not legal_after(history=four, run=[FixedRoot(key="C", degree=_TONIC)], max_root_run=_CAP_TWO)
    assert legal_after(history=four, run=[FixedRoot(key="C", degree=_SUBDOMINANT)], max_root_run=_CAP_TWO)
