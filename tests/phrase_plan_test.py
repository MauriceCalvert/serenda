"""The phrase plan: a body arrives before its last bar, and nothing it does breaks a contract.

Every check here is falsifiable and ships with the construction it must reject (E007). The
rejects are named in each docstring, because a checker whose failing case is not written down is
a checker nobody can argue with.
"""
import random

from common.constants_harmonic_grammar import MOTION_FIFTH
from common.constants_phrase_grammar import (
    PHRASE_CLOSES,
    PHRASE_LENGTH_WEIGHTS,
    PHRASE_MIN_BARS,
)
from planner.harmonic_grammar import (
    DOMINANT_CLOSE,
    OPEN_CLOSE,
    PhraseSpan,
    TONIC_CLOSE,
    motion_class,
    plan_phrased_progression,
)
from planner.key_planner import key_at_bar
from planner.phrase_plan import plan_phrased_body, plan_phrases

_HOME: list[tuple[int, str]] = [(1, "C")]
_MODULATING: list[tuple[int, str]] = [(1, "C"), (13, "G"), (21, "C")]
_SEEDS: tuple[int, ...] = tuple(range(1000, 1024))


def _phrases(*, bars: int = 27, journey=None, seed: int = 1000,
             terminal=TONIC_CLOSE, avoid=frozenset(), start_bar: int = 2):
    return plan_phrases(
        start_bar=start_bar, bars=bars, key_journey=journey or _HOME,
        rng=random.Random(seed), terminal_close=terminal, avoid=avoid)


def check_phrases_tile_the_body_exactly():
    """Contiguous, no gap, no overlap, summing to the body. REJECTS a fitting that leaves a
    remainder unabsorbed (the degrees would then be short and the device tiling downstream would
    silently desynchronise) and one that overshoots."""
    for seed in _SEEDS:
        for bars in (8, 12, 27, 30, 41):
            ph = _phrases(bars=bars, seed=seed)
            assert sum(p.bars for p in ph) == bars, f"seed {seed}, {bars} bars: {ph}"
            bar = 2
            for p in ph:
                assert p.start_bar == bar, f"seed {seed}: phrase at {p.start_bar}, expected {bar}"
                bar += p.bars


def check_no_phrase_straddles_a_key_boundary():
    """Rule 1. A phrase's every bar sounds in the phrase's own key. REJECTS a plan that fits
    lengths over the whole body before cutting at the key journey -- a close spelled half in the
    outgoing key and half in the incoming one is not a close."""
    for seed in _SEEDS:
        for p in _phrases(bars=27, journey=_MODULATING, seed=seed):
            for bar in range(p.start_bar, p.start_bar + p.bars):
                actual = key_at_bar(key_journey=_MODULATING, bar=bar)
                assert actual == p.key, (
                    f"seed {seed}: phrase at {p.start_bar} claims {p.key} but bar {bar} is "
                    f"{actual}")


def check_consecutive_drawn_lengths_differ():
    """The one measured constraint on spacing (constants_phrase_grammar section 2: no movement in
    the slice has all its gaps equal). REJECTS a plan whose phrases are a constant length -- an
    invariant cell over equal phrases is the loop the campaign removed, wearing a new name.

    Only the DRAWN lengths are constrained: the last phrase of a region absorbs the remainder, so
    the final pair may match by arithmetic. The check therefore ignores each region's last two."""
    for seed in _SEEDS:
        ph = _phrases(bars=41, seed=seed)
        drawn = [p.bars for p in ph][:-2]
        for a, b in zip(drawn, drawn[1:]):
            assert a != b, f"seed {seed}: consecutive drawn phrase lengths both {a}: {ph}"


def check_a_body_of_one_length_would_be_rejected():
    """The reject fixture for the check above, stated as data rather than as prose: a uniform
    plan must fail the same predicate the real plans pass."""
    uniform = [4, 4, 4, 4, 4]
    offenders = [a for a, b in zip(uniform, uniform[1:]) if a == b]
    assert offenders, "the uniform fixture must be rejected by the differ predicate"


def check_the_terminal_contract_is_stated_verbatim():
    """Rule 3. Each caller's endpoint contract survives phrasing untouched -- the device schedule
    resolves home (#0053), the fortspinnung wheel delivers V and never stands on the tonic, the
    arch's spin closes nothing. REJECTS a plan that draws the LAST phrase's close from the menu."""
    for seed in _SEEDS:
        for terminal in (TONIC_CLOSE, DOMINANT_CLOSE, OPEN_CLOSE):
            ph = _phrases(seed=seed, terminal=terminal,
                          avoid=frozenset({1}) if terminal == OPEN_CLOSE else frozenset())
            assert ph[-1].close == terminal, f"seed {seed}: terminal {ph[-1].close} != {terminal}"


def check_the_body_still_ends_on_its_contract_degrees():
    """The contract read off the DEGREES rather than off the plan, so a walk that ignored the
    terminal close would fail even though the plan stated it. REJECTS a phrased walk that appends
    its own ending after the last phrase."""
    for seed in _SEEDS:
        degrees, _ph = plan_phrased_body(
            start_bar=2, bars=27, key_journey=_HOME, rng=random.Random(seed),
            terminal_close=TONIC_CLOSE)
        assert degrees[-2:] == TONIC_CLOSE, f"seed {seed}: body ends {degrees[-2:]}"
        degrees, _ph = plan_phrased_body(
            start_bar=2, bars=27, key_journey=_HOME, rng=random.Random(seed),
            terminal_close=DOMINANT_CLOSE)
        assert degrees[-1:] == DOMINANT_CLOSE, f"seed {seed}: body ends {degrees[-1:]}"


def check_a_withheld_degree_never_sounds_anywhere():
    """The arch's tonic-withheld spin, enforced over the CLOSES as well as the free walk. REJECTS
    a close menu row containing the withheld degree being drawn anyway -- which is exactly what a
    plan that filtered only the walk would do, and would silently break the phase's contract that
    the arch has somewhere left to arrive."""
    for seed in _SEEDS:
        degrees, ph = plan_phrased_body(
            start_bar=6, bars=20, key_journey=_HOME, rng=random.Random(seed),
            terminal_close=OPEN_CLOSE, opening_degree=4, avoid=frozenset({1}))
        assert 1 not in degrees, f"seed {seed}: the withheld tonic sounds: {degrees}"
        for p in ph:
            assert 1 not in p.close, f"seed {seed}: phrase close {p.close} states the tonic"


def check_a_tonic_close_would_be_rejected_under_the_withhold():
    """The reject fixture for the check above: every menu row that states degree 1 must be
    filtered out, and the menu must still be non-empty afterwards."""
    withheld = frozenset({1})
    rejected = [n for n, degrees, _w in PHRASE_CLOSES if set(degrees) & withheld]
    kept = [n for n, degrees, _w in PHRASE_CLOSES if not (set(degrees) & withheld)]
    assert rejected, "no menu row states the tonic, so the withhold filter is untested"
    assert kept, "withholding the tonic must still leave a legal close (the half closes)"


def check_the_walk_runs_through_the_phrase_seams():
    """Rule 2, read off the property it exists to protect: the literal-repeat law (a root stated
    three times running, or a two-root alternation turned three times) must hold ACROSS phrase
    boundaries and not just inside one phrase.

    REJECTS a walk that restarts its loop-guard history at each phrase, which is what a naive
    concatenation of independent per-phrase walks does -- and which the spun families render as
    literally repeated bars."""
    for seed in _SEEDS:
        degrees, _ph = plan_phrased_body(
            start_bar=2, bars=41, key_journey=_MODULATING, rng=random.Random(seed),
            terminal_close=TONIC_CLOSE)
        for i in range(len(degrees) - 2):
            assert not (degrees[i] == degrees[i + 1] == degrees[i + 2]), (
                f"seed {seed}: root {degrees[i]} stated 3x at bar index {i}: {degrees}")
        for i in range(len(degrees) - 4):
            window = degrees[i:i + 5]
            assert not (window[0] == window[2] == window[4] and window[1] == window[3]
                        and window[0] != window[1]), (
                f"seed {seed}: alternation {window} turned three times at index {i}")


def check_the_close_menu_states_no_prolongation_close():
    """The authored omission, made falsifiable. Bach's commonest interior close is `1 -> 1` (92 of
    223 IACs), but this engine tiles one invariant cell per chord, so a repeated root renders as a
    literally repeated bar and announces nothing. REJECTS a menu row whose two degrees are equal."""
    for name, degrees, _w in PHRASE_CLOSES:
        assert len(set(degrees)) == len(degrees), (
            f"close {name!r} = {degrees} repeats a root. A prolongation close is inaudible in "
            f"this texture and renders as a bar repeat (constants_phrase_grammar section 1).")


def check_every_close_is_two_bars_and_reachable():
    """Structural sanity on the menu: a close occupies the phrase's last two bars, so a phrase of
    PHRASE_MIN_BARS still has one free bar to walk. REJECTS a menu row longer than the minimum
    phrase, which would make the shortest phrase all punctuation and no sentence."""
    for name, degrees, weight in PHRASE_CLOSES:
        assert len(degrees) < PHRASE_MIN_BARS, f"close {name!r} leaves no free bar"
        assert weight > 0, f"close {name!r} has weight {weight}"
        assert all(1 <= d <= 7 for d in degrees), f"close {name!r} is not diatonic: {degrees}"


def check_the_close_menu_and_length_leave_room_under_the_fifth_band():
    """The arithmetic that keeps the campaign's headline honest, as a check rather than a hope.

    A phrase spends TWO of its barlines on punctuation -- the close, and the approach into the
    close's first degree -- so

        fifth ~= (2 / L) * P(fifth at a close) + (1 - 2 / L) * P(fifth in the free walk)

    Both probabilities are MEASURED on the 18-piece sweep (0.593 and 0.17), and the model is
    trusted because it was falsified first: at the originally authored mean length of 5.0 it
    predicted 0.339 and the sweep measured 0.340.

    REJECTS two things at once, which is why it is one check and not two: a close menu authored
    from the cadence LABELS (0.741 fifths, so the punctuation alone would spend 0.18 of barlines),
    and a mean phrase length short enough that even this menu cannot fit -- the first draft's 5.0
    fails it, which is the failure that produced the current 8.1."""
    total = sum(w for _n, _d, w in PHRASE_CLOSES)
    fifths = sum(
        w for _n, degrees, w in PHRASE_CLOSES
        if motion_class(semitones=_pc_gap(degrees)) == MOTION_FIFTH)
    mean_len = (sum(n * w for n, w in PHRASE_LENGTH_WEIGHTS)
                / sum(w for _n, w in PHRASE_LENGTH_WEIGHTS))
    at_close, in_walk = 0.593, 0.17     # measured, 18-piece prelude_fortspinnung sweep
    band = 1.5 * 0.187                  # campaign section 4's acceptance band
    punctuated = 2.0 / mean_len
    predicted = punctuated * (fifths / total) * (at_close / 0.566) + (
        1 - punctuated) * in_walk
    assert predicted < band, (
        f"the close menu ({fifths / total:.3f} fifths) at mean phrase length {mean_len:.1f} "
        f"predicts a sweep fifth share of {predicted:.3f}, outside the {band:.3f} band")


def _pc_gap(degrees: tuple[int, ...]) -> int:
    """The folded semitone motion of a two-degree close in C major -- the frame the menu's shares
    were measured in. Major and minor differ on a handful of pairs; the check is about the menu's
    shape, not about one key."""
    pcs = (0, 2, 4, 5, 7, 9, 11)
    return pcs[degrees[-1] - 1] - pcs[degrees[0] - 1]


def check_phrasing_is_deterministic():
    """A005. Same seed, same plan and same degrees -- twice."""
    for seed in (1000, 1007):
        a = plan_phrased_body(start_bar=2, bars=30, key_journey=_MODULATING,
                              rng=random.Random(seed), terminal_close=TONIC_CLOSE)
        b = plan_phrased_body(start_bar=2, bars=30, key_journey=_MODULATING,
                              rng=random.Random(seed), terminal_close=TONIC_CLOSE)
        assert a == b, f"seed {seed} is not reproducible"


def check_a_short_body_is_one_phrase_and_still_closes():
    """A region below the minimum has no room to be phrased; it must still state its contract
    rather than emit a headless walk. REJECTS a fitting that returns zero phrases for a 1-bar
    region (the walk would then produce no degrees and the assert in plan_phrased_body fires)."""
    for bars in (1, 2, 3):
        degrees, ph = plan_phrased_body(
            start_bar=2, bars=bars, key_journey=_HOME, rng=random.Random(1000),
            terminal_close=TONIC_CLOSE)
        assert len(degrees) == bars, f"{bars}-bar body produced {len(degrees)} degrees"
        assert len(ph) == 1, f"{bars}-bar body produced {len(ph)} phrases"
        assert degrees[-1] == 1, f"{bars}-bar body must still resolve home, got {degrees}"


def check_the_one_phrase_case_matches_the_unphrased_walk():
    """`plan_grammar_progression` is the one-phrase case of the phrased walk (A002: one walker,
    not two). REJECTS a refactor that leaves the two implementations able to drift apart."""
    from planner.harmonic_grammar import plan_grammar_progression
    for seed in _SEEDS:
        one = plan_grammar_progression(
            bars=17, key="C", rng=random.Random(seed), close=TONIC_CLOSE)
        many = plan_phrased_progression(
            phrases=(PhraseSpan(bars=17, key="C", close=TONIC_CLOSE),),
            rng=random.Random(seed))
        assert one == many, f"seed {seed}: {one} != {many}"


# --- The held pedal (prelude_break_plan.md B1b: the pedal-prelude opening) ----------------------

# A three-bar tonic pedal over the body's first bars, as `device_schedule_pedal.held_degrees` hands it.
_TONIC_PEDAL: dict[int, int] = {0: 1, 1: 1, 2: 1}
# A first key region of four bars: one phrase whose drawn close lands on bars 3-4 (indices 2-3), so
# its first degree sits on the pedal's last bar.
_SHORT_FIRST_REGION: list[tuple[int, str]] = [(1, "C"), (5, "G"), (13, "C")]


def check_roots_without_a_degree_are_the_triads_that_lack_it():
    """REJECTS a reading that keeps V over a tonic pedal or withholds IV or vi."""
    from planner.harmonic_grammar import roots_without
    assert roots_without(degree=1) == frozenset({2, 3, 5, 7})
    assert roots_without(degree=5) == frozenset({2, 4, 6, 7}), "5 is the fifth of I, third of iii, root of V"
    import pytest
    with pytest.raises(AssertionError, match="diatonic degree"):
        roots_without(degree=8)


def check_the_walk_keeps_the_held_degree_a_chord_tone_under_the_pedal():
    """Every held bar sounds I, IV or vi over a tonic pedal, and the walk after it is free. REJECTS
    a walk blind to `held`: unconstrained, the second bar reaches ii, iii, V or vii on many seeds."""
    reached_off_pedal: bool = False
    for seed in _SEEDS:
        held, _ph = plan_phrased_body(start_bar=1, bars=20, key_journey=_HOME, rng=random.Random(seed),
                                      terminal_close=TONIC_CLOSE, max_root_run=1, held=_TONIC_PEDAL)
        assert held[0] == 1 and all(d in (1, 4, 6) for d in held[:3]), f"seed {seed}: {held[:3]}"
        free, _ph = plan_phrased_body(start_bar=1, bars=20, key_journey=_HOME, rng=random.Random(seed),
                                      terminal_close=TONIC_CLOSE, max_root_run=1)
        reached_off_pedal = reached_off_pedal or any(d not in (1, 4, 6) for d in free[:3])
    assert reached_off_pedal, "the fixture cannot fail: no unheld walk left I/IV/vi in its first bars"


def check_a_close_landing_on_the_pedal_is_drawn_from_the_closes_that_keep_it():
    """A phrase whose close starts on a held bar draws only plagal IV-I or half_tonic I-V there.
    REJECTS an unfiltered close draw, which lands authentic V-I on the pedal on some seed."""
    unfiltered_off: bool = False
    for seed in _SEEDS:
        ph = plan_phrases(start_bar=1, bars=16, key_journey=_SHORT_FIRST_REGION,
                          rng=random.Random(seed), terminal_close=TONIC_CLOSE, held=_TONIC_PEDAL)
        assert ph[0].bars == 4 and ph[0].close[0] in (1, 4, 6), f"seed {seed}: {ph[0]}"
        free = plan_phrases(start_bar=1, bars=16, key_journey=_SHORT_FIRST_REGION,
                            rng=random.Random(seed), terminal_close=TONIC_CLOSE)
        unfiltered_off = unfiltered_off or free[0].close[0] not in (1, 4, 6)
    assert unfiltered_off, "the fixture cannot fail: no unfiltered draw closed off the pedal"


def check_an_authored_close_on_the_pedal_without_its_degree_is_refused():
    """The walk cannot edit an authored close, so a V-I close stated over a tonic pedal throws by
    name. REJECTS a walk that silently sounds V over the held tonic."""
    import pytest
    with pytest.raises(AssertionError, match="without the held degree"):
        plan_phrased_progression(
            phrases=(PhraseSpan(bars=3, key="C", close=TONIC_CLOSE),
                     PhraseSpan(bars=6, key="C", close=TONIC_CLOSE)),
            rng=random.Random(1000), max_root_run=1, held=_TONIC_PEDAL)
