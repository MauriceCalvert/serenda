"""The body walk plans against the roots that SOUND (#0527): fixed roots, the final approach, key seams.

The device-schedule walk (`plan_phrased_body` -> `plan_phrased_progression`) now takes the roots later
passes fix (the final prep, a seam pivot, the gather) before it draws, and reads its literal-repeat law
over root sets in pitch classes. Each check runs 300 seeds and ships the walk or construction it must
reject (E007): the same walk without the fixed roots, a raw-degree seam comparison, an unmarked hold.
"""
from __future__ import annotations

import random

import pytest

from planner.fixed_roots import FixedRoot, final_approach, legal_after, root_set
from planner.harmonic_grammar import OPEN_CLOSE, TONIC_CLOSE, PhraseSpan, plan_phrased_progression
from planner.key_planner import key_at_bar
from planner.phrase_plan import plan_phrased_body
from theory.grid_harmony import natural_scale_pcs, triad_pcs

_FIRST_SEED: int = 1
_SEED_COUNT: int = 300
_SEEDS: tuple[int, ...] = tuple(range(_FIRST_SEED, _FIRST_SEED + _SEED_COUNT))
_CAP_ONE: int = 1               # the device-schedule body's one-root-per-bar cap (operator 2026-08-16)
_TONIC, _SUPERTONIC, _MEDIANT, _SUBDOMINANT, _DOMINANT, _SUBMEDIANT = 1, 2, 3, 4, 5, 6
_D, _E, _F, _G, _B = 2, 4, 5, 7, 11
_PREP_BARS: int = 2             # the final prep: V/V on the body's penultimate bar, V on its last
_HALF_CLOSE: tuple[int, ...] = (_SUBDOMINANT, _DOMINANT)
# The two-phrase walk the override check fixes roots into: a C phrase closing (5, 1), a G phrase (4, 5).
_C_BARS, _G_BARS = 8, 9
_C_CLOSE_LAST: int = _C_BARS - 1                # the (5, 1) close's I
_G_CLOSE_LAST: int = _C_BARS + _G_BARS - 1      # the (4, 5) close's V
_FREE_BAR: int = 3                              # a free bar of the C phrase
# A one-phrase open walk ending on the gather's arc: V7, V7 held, V7 held, I on its last four bars.
_GATHER_WALK_BARS: int = 12
_GATHER_BARS: int = 4
_GATHER_START: int = _GATHER_WALK_BARS - _GATHER_BARS

Journey = list[tuple[int, str]]

# The approach law spelled out note by note, independent of `final_approach` (fixed_roots_test proves
# that one): the roots and the members the bar before the final V/V may not sound.
_FORBIDDEN_BEFORE_PREP: dict[str, tuple[frozenset[int], frozenset[int]]] = {
    "C": (frozenset({_D, _G, _B}), frozenset({_F})),
    "Am": (frozenset({_B, _E, _G}), frozenset({_D, _F})),
}

# (home, start bar, body bars, journey) -- each ends on at least the prep's two bars in the home key.
_PREP_BODIES: tuple[tuple[str, int, int, Journey], ...] = (
    ("C", 2, 27, [(1, "C")]),
    # A one-bar region of the home dominant right before the prep: its only closing roots are home V and
    # home II (the F/6 shape, `phrase_close_fit.closed_by_fixed`).
    ("C", 2, 27, [(1, "C"), (13, "G"), (21, "C"), (26, "G"), (27, "C")]),
    ("Am", 2, 27, [(1, "Am"), (9, "C"), (15, "Am")]),
)

# Journeys with many seams, short regions (zero-free phrases) and minor keys, for the seam law.
_SEAM_BODIES: tuple[tuple[str, int, int, Journey], ...] = (
    ("C", 2, 27, [(1, "C"), (9, "G"), (15, "Am"), (20, "F"), (24, "C")]),
    ("D", 2, 20, [(1, "D"), (6, "A"), (8, "Bm"), (9, "G"), (12, "Em"), (14, "D")]),
    ("Am", 2, 24, [(1, "Am"), (7, "C"), (11, "Dm"), (12, "F"), (16, "Em"), (19, "Am")]),
    ("G", 2, 22, [(1, "G"), (7, "D"), (11, "G"), (15, "C"), (18, "G")]),
)


# The two device-schedule bodies whose minor-home walk once cornered itself before the prep, at the seed
# that did it (outside `_SEEDS`): the free bars drew i, III, i, III and left L-2 no root the approach admits.
_MINOR_CORNERS: tuple[tuple[str, int, int, Journey, int], ...] = (
    ("Am", 2, 27, [(1, "Am"), (9, "C"), (15, "Am")], 320),
    ("Am", 2, 24, [(1, "Am"), (7, "C"), (11, "Dm"), (12, "F"), (16, "Em"), (19, "Am")], 453),
)
# The constructed corner: an open Am phrase with i, III, i stated on three bars and the prep on its last two,
# so L-3 is the one free bar between the stated alternation and L-2.
_CORNER_BARS: int = 12
_CORNER_ALTERNATION: tuple[int, ...] = (_TONIC, _MEDIANT, _TONIC)
_CORNER_L3: int = _CORNER_BARS - 4
_CORNER_FIRST: int = _CORNER_L3 - len(_CORNER_ALTERNATION)

def _prep(*, home: str, last: int) -> dict[int, FixedRoot]:
    """The final prep as `device_schedule_sounding_roots._tail` states it: V/V (approach-guarded), V."""
    return {last - 1: FixedRoot(key=home, degree=_SUPERTONIC, approach=final_approach(home=home)),
            last: FixedRoot(key=home, degree=_DOMINANT)}


def _body(*, home: str, start: int, bars: int, journey: Journey, seed: int, prep: bool) -> tuple[int, ...]:
    """The device-schedule body walk: no terminal close of its own, the tail stated by the prep."""
    last: int = start + bars - 1
    degrees, _phrases = plan_phrased_body(
        start_bar=start, bars=bars, key_journey=journey, rng=random.Random(seed),
        terminal_close=OPEN_CLOSE, max_root_run=_CAP_ONE, fixed=_prep(home=home, last=last) if prep else None)
    return degrees


def _keys(*, start: int, bars: int, journey: Journey) -> list[str]:
    """Each body bar's key."""
    return [key_at_bar(key_journey=journey, bar=start + i) for i in range(bars)]


def _shares_root(a: tuple[str, int], b: tuple[str, int]) -> bool:
    """Whether two (key, degree) bars sound one root: their root sets meet, in pitch classes."""
    return bool(root_set(key=a[0], degree=a[1]) & root_set(key=b[0], degree=b[1]))


def _raw_degree_repeat(a: tuple[str, int], b: tuple[str, int]) -> bool:
    """The reading the walk used to make across a seam: two bars repeat when their DEGREES are equal."""
    return a[1] == b[1]


def check_fixed_roots_are_stated_verbatim_and_override_a_close() -> None:
    """A fixed root sounds on its bar in every seed, on a free bar and over a close's bar alike (iii over
    the C phrase's (5, 1) close's I, G's ii -- a pivot -- over the G phrase's (4, 5) close's V), and the
    close's other bar is untouched. REJECTS vacuity: the same walk without them states each close's own
    degree there in every seed, and draws something other than vi on the free bar in some."""
    phrases: tuple[PhraseSpan, ...] = (PhraseSpan(bars=_C_BARS, key="C", close=TONIC_CLOSE),
                                       PhraseSpan(bars=_G_BARS, key="G", close=_HALF_CLOSE))
    fixed: dict[int, FixedRoot] = {_FREE_BAR: FixedRoot(key="C", degree=_SUBMEDIANT),
                                   _C_CLOSE_LAST: FixedRoot(key="C", degree=_MEDIANT),
                                   _G_CLOSE_LAST: FixedRoot(key="G", degree=_SUPERTONIC)}
    free_bar_differs: bool = False
    for seed in _SEEDS:
        degrees: tuple[int, ...] = plan_phrased_progression(
            phrases=phrases, rng=random.Random(seed), max_root_run=_CAP_ONE, fixed=fixed)
        assert all(degrees[bar] == root.degree for bar, root in fixed.items()), f"seed {seed}: {degrees}"
        assert (degrees[_C_CLOSE_LAST - 1], degrees[_G_CLOSE_LAST - 1]) == (TONIC_CLOSE[0], _HALF_CLOSE[0]), (
            f"seed {seed}: a close's unfixed bar moved: {degrees}")
        unfixed: tuple[int, ...] = plan_phrased_progression(
            phrases=phrases, rng=random.Random(seed), max_root_run=_CAP_ONE)
        assert (unfixed[_C_CLOSE_LAST], unfixed[_G_CLOSE_LAST]) == (TONIC_CLOSE[-1], _HALF_CLOSE[-1]), (
            f"seed {seed}: {unfixed}")
        free_bar_differs = free_bar_differs or unfixed[_FREE_BAR] != _SUBMEDIANT
    assert free_bar_differs, "the unfixed walk drew vi on the free bar in every seed, so its override is untested"


def check_a_fixed_root_in_another_key_than_its_bar_is_refused() -> None:
    """A fixed root is a degree of the key its bar is spelled in; one stated in G on a C bar would have
    the walk and the grid read two keys, and is refused."""
    phrases: tuple[PhraseSpan, ...] = (PhraseSpan(bars=_C_BARS, key="C", close=TONIC_CLOSE),)
    with pytest.raises(AssertionError, match="fixed root is stated in G"):
        plan_phrased_progression(phrases=phrases, rng=random.Random(_FIRST_SEED), max_root_run=_CAP_ONE,
                                 fixed={_C_CLOSE_LAST: FixedRoot(key="G", degree=_SUBDOMINANT)})


def _bar_before_prep(*, home: str, start: int, bars: int, journey: Journey, degrees: tuple[int, ...]) -> tuple[str, int]:
    """(key, degree) of the bar before the final prep."""
    index: int = bars - _PREP_BARS - 1
    return key_at_bar(key_journey=journey, bar=start + index), degrees[index]


def check_the_bar_before_the_final_prep_obeys_the_approach() -> None:
    """With the prep fixed on the last two bars, the bar before never sounds the V/V's root, V or vii, nor
    a chord holding the natural of a pitch the V/V raises -- in the home key or in the one-bar dominant
    region the F/6 shape puts there -- and the prep itself sounds V/V, V."""
    for home, start, bars, journey in _PREP_BODIES:
        roots, members = _FORBIDDEN_BEFORE_PREP[home]
        for seed in _SEEDS:
            degrees: tuple[int, ...] = _body(home=home, start=start, bars=bars, journey=journey, seed=seed, prep=True)
            assert degrees[-_PREP_BARS:] == (_SUPERTONIC, _DOMINANT), f"{home} seed {seed}: {degrees}"
            key, degree = _bar_before_prep(home=home, start=start, bars=bars, journey=journey, degrees=degrees)
            assert not root_set(key=key, degree=degree) & roots, (
                f"{home} {journey} seed {seed}: the bar before the V/V is {key} degree {degree}: {degrees}")
            assert not triad_pcs(key=key, root_degree=degree) & members, (
                f"{home} {journey} seed {seed}: the bar before the V/V holds a cross-relation: {key} {degree}")


def check_the_same_walk_without_the_prep_breaks_the_approach() -> None:
    """The must-reject: the same bodies walked without the fixed prep put the V/V's root (home degree 2)
    or V on the bar before it in some seed, so the approach check above is not vacuous."""
    for home, start, bars, journey in _PREP_BODIES:
        home_pcs: tuple[int, ...] = natural_scale_pcs(key=home)
        target: frozenset[int] = frozenset({home_pcs[_SUPERTONIC - 1], home_pcs[_DOMINANT - 1]})
        hit: bool = False
        for seed in _SEEDS:
            degrees: tuple[int, ...] = _body(home=home, start=start, bars=bars, journey=journey, seed=seed, prep=False)
            key, degree = _bar_before_prep(home=home, start=start, bars=bars, journey=journey, degrees=degrees)
            hit = hit or natural_scale_pcs(key=key)[degree - 1] in target
        assert hit, f"{home} {journey}: no unfixed seed sounded home ii or V before the prep"


def check_no_two_adjacent_bars_share_a_root_across_key_seams() -> None:
    """At cap 1 no two adjacent body bars sound one root, read as root sets in pitch classes over
    modulating journeys with short regions and minor keys -- every seam included, and there are seams."""
    seams: int = 0
    for home, start, bars, journey in _SEAM_BODIES:
        keys: list[str] = _keys(start=start, bars=bars, journey=journey)
        seams += sum(a != b for a, b in zip(keys, keys[1:]))
        for seed in _SEEDS:
            degrees: tuple[int, ...] = _body(home=home, start=start, bars=bars, journey=journey, seed=seed, prep=True)
            bars_: list[tuple[str, int]] = list(zip(keys, degrees))
            for i, (a, b) in enumerate(zip(bars_, bars_[1:])):
                assert not _shares_root(a, b), (
                    f"{journey} seed {seed}: body bars {start + i} and {start + i + 1} sound one root "
                    f"({a} -> {b}): {degrees}")
    assert seams, "no journey has a key seam, so the seam law is untested"


def check_a_raw_degree_comparison_passes_a_seam_that_repeats_a_root() -> None:
    """The must-reject for the seam check: D major's I then G major's V both sound D. A raw-degree
    comparison (1 against 5) passes it; the sounding comparison the check reads refuses it."""
    outgoing: tuple[str, int] = ("D", _TONIC)
    incoming: tuple[str, int] = ("G", _DOMINANT)
    assert not _raw_degree_repeat(outgoing, incoming), "the fixture's degrees must differ"
    assert _shares_root(outgoing, incoming), "D major I and G major V sound D on both sides of the seam"


def check_a_hold_may_repeat_the_previous_root() -> None:
    """The gather's arc -- V7, V7 held, V7 held, I -- is stated verbatim at cap 1, and the bar before it
    is not V. REJECTS the same arc with the holds unmarked: no bar can then stand before it."""
    phrases: tuple[PhraseSpan, ...] = (PhraseSpan(bars=_GATHER_WALK_BARS, key="C", close=OPEN_CLOSE),)
    last: int = _GATHER_WALK_BARS - 1
    arc: dict[int, FixedRoot] = {
        bar: FixedRoot(key="C", degree=_DOMINANT, hold=bar > _GATHER_START) for bar in range(_GATHER_START, last)}
    arc[last] = FixedRoot(key="C", degree=_TONIC)
    for seed in _SEEDS:
        degrees: tuple[int, ...] = plan_phrased_progression(
            phrases=phrases, rng=random.Random(seed), max_root_run=_CAP_ONE, fixed=arc)
        assert degrees[_GATHER_START:] == (*(_DOMINANT,) * (_GATHER_BARS - 1), _TONIC), f"seed {seed}: {degrees}"
        assert degrees[_GATHER_START - 1] != _DOMINANT, f"seed {seed}: the bar before the gather is V: {degrees}"
    unmarked: dict[int, FixedRoot] = {bar: FixedRoot(key=r.key, degree=r.degree) for bar, r in arc.items()}
    with pytest.raises(AssertionError, match="no root of C may stand"):
        plan_phrased_progression(phrases=phrases, rng=random.Random(_FIRST_SEED), max_root_run=_CAP_ONE,
                                 fixed=unmarked)


def check_the_walk_never_draws_a_root_that_corners_a_later_bar() -> None:
    """A free bar may not draw a root that is legal where it stands but leaves a LATER bar no legal root
    (#0527). In a minor home the final approach admits two roots, i and III; after i, III, i, a III on L-3
    is legal where it stands, and then L-2 can take neither (i turns the alternation a third time, III
    repeats). A walk that looked ahead only into the stated run on the NEXT bar drew into that corner -- the
    two device-schedule bodies of `_MINOR_CORNERS`, at their seeds -- and the completion lookahead never
    does. REJECTS the one-step reading: it admits III on L-3, and nothing may then stand on L-2."""
    home: str = "Am"
    phrases: tuple[PhraseSpan, ...] = (PhraseSpan(bars=_CORNER_BARS, key=home, close=OPEN_CLOSE),)
    fixed: dict[int, FixedRoot] = {
        _CORNER_FIRST + k: FixedRoot(key=home, degree=d) for k, d in enumerate(_CORNER_ALTERNATION)}
    fixed.update(_prep(home=home, last=_CORNER_BARS - 1))
    history: list[frozenset[int]] = [root_set(key=home, degree=d) for d in _CORNER_ALTERNATION]
    mediant: FixedRoot = FixedRoot(key=home, degree=_MEDIANT)
    assert legal_after(history=history, run=[mediant], max_root_run=_CAP_ONE), (
        "III after i, III, i must be legal where it stands, or the corner is not a lookahead's to see")
    cornered: list[frozenset[int]] = [*history, root_set(key=home, degree=_MEDIANT)]
    prep: list[FixedRoot] = [fixed[_CORNER_BARS - 2], fixed[_CORNER_BARS - 1]]
    assert not any(legal_after(history=cornered, run=[FixedRoot(key=home, degree=d), *prep], max_root_run=_CAP_ONE)
                   for d in range(1, 8)), "after i, III, i, III no root may stand before the V/V: that is the corner"
    for seed in _SEEDS:
        degrees: tuple[int, ...] = plan_phrased_progression(
            phrases=phrases, rng=random.Random(seed), max_root_run=_CAP_ONE, fixed=fixed)
        assert degrees[_CORNER_L3] != _MEDIANT, f"seed {seed}: L-3 drew III into the corner: {degrees}"
    for home_, start, bars, journey, seed in _MINOR_CORNERS:
        degrees = _body(home=home_, start=start, bars=bars, journey=journey, seed=seed, prep=True)
        key, degree = _bar_before_prep(home=home_, start=start, bars=bars, journey=journey, degrees=degrees)
        roots, members = _FORBIDDEN_BEFORE_PREP[home_]
        assert not root_set(key=key, degree=degree) & roots and not triad_pcs(key=key, root_degree=degree) & members, (
            f"{journey} seed {seed}: the bar before the V/V is {key} degree {degree}: {degrees}")
