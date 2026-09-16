"""The authored bar-to-bar root-motion grammar -- what replaces the descending-fifths cycle.

`device_isa.next_progression` walked one shared `_FIFTHS_CYCLE` cursor for every spun span of
every device-schedule prelude, unbroken across span boundaries. Measured, that path takes a fifth
on 0.657 of barlines against Bach's 0.187, and its mean consecutive-circle run is 10.71 bars
against his 1.39 -- our AVERAGE chain is twice his longest WTC chain, which is a difference of
kind rather than degree (harmonic_grammar_campaign.md section 1.1).

This module is the PHRASED ORCHESTRATION of the walk -- which phrases, walked how, closing on
what. The per-bar draw it calls (the class-transition table, the direction rule) and the run-cap
guards that keep the draw off the shapes the spun engine cannot render live next door in
`harmonic_grammar_sampler` (split for M008); this module holds the walk that strings those draws
into a body. The draw is an EXPLICIT authored sampler measured, not fitted -- the corpus-learning
postmortem forbids learning the structure statistically -- and the circle of fifths is demoted
there from fabric to incident (P(fifth|fifth) 0.239, halved by the reversal rule), which is how
Bach's mean run of 1.39 arises. A genre wanting a DECLARED circle device (the circle-of-fifths
minuet, the fortspinnung wheel) keeps its own station constants and never reaches here.

The walk is tonic-anchored at both ends, exactly as `progression_planner` anchors its cycle: the
last bar resolves home so the span hands cleanly to the cadence stamp (#0053) and the penultimate
bar is the dominant.

**The walk is PHRASED.** `plan_phrased_progression` walks a whole body as a sequence of
`PhraseSpan`s, each ending on its own authored close, with the walk state -- the degree, the
previous class, the previous signed motion and the whole degree history the loop guard reads --
carried straight THROUGH every phrase boundary. That continuity is the point: a phrase boundary
injects a GOAL, it does not reset the fabric. `plan_grammar_progression` is the one-phrase case of
it, so there is one walker and not two (A002). Which phrases a body gets -- how long, in which
key, closing how -- is `planner.phrase_plan`'s decision, not this module's.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from common.constants_harmonic_grammar import MOTION_SAME
from planner.harmonic_grammar_sampler import (
    _close_is_reachable,
    _fold,
    _forbidden_next,
    _next_degree,
    motion_class,
)
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs

# The degree the walk opens on, and the default authored close: resolve home, approached by its
# dominant. Not a tuning choice -- it is `progression_planner`'s existing endpoint contract, kept
# identical so the cadence handoff is unchanged by this module.
_HOME_DEGREE: int = 1
_DOMINANT_DEGREE: int = 5
# The default authored close, and the body-terminal contract of every caller that hands to the
# shared cadence stamp. Public because `planner.phrase_plan` states it as the LAST phrase's close
# and the three terminal contracts must be named in one place, not re-spelled per model.
TONIC_CLOSE: tuple[int, ...] = (_DOMINANT_DEGREE, _HOME_DEGREE)
_TONIC_CLOSE: tuple[int, ...] = TONIC_CLOSE
# The fortspinnung wheel's close: it delivers V to the cadence stamp and never stands on the tonic
# as the terminal body bar (design 4.1, no premature resolution / double cadence).
DOMINANT_CLOSE: tuple[int, ...] = (_DOMINANT_DEGREE,)
# A phase that closes nothing and hands to a pedal rather than a cadence (the WTC arch's SPIN).
OPEN_CLOSE: tuple[int, ...] = ()


@dataclass(frozen=True)
class PhraseSpan:
    """One phrase as the WALKER sees it: how many bars, in which key, ending on which degrees.

    Deliberately not `planner.phrase_plan.Phrase` -- that carries the phrase's musical identity
    (its named close kind, its absolute bar) and is decided one layer up. This is the walker's
    own input type, so the grammar stays a pure sampler with no dependency on the thing that
    schedules it (A009: the planner layer does not import its own scheduler back).

    *close* is appended VERBATIM after the free walk. `bars <= len(close)` is legal and means the
    phrase is all close, truncated from the FRONT so the final bar -- the bar that matters -- is
    kept.
    """

    bars: int
    key: str
    close: tuple[int, ...]


# The diatonic steps a root's triad stacks above it: root, third, fifth.
_TRIAD_STEPS: frozenset[int] = frozenset({0, 2, 4})
_DIATONIC_STEPS: int = 7


def roots_without(*, degree: int) -> frozenset[int]:
    """The roots whose diatonic TRIAD lacks *degree* -- the chords a bass HOLDING that degree may not
    sound under at bar level. Over a tonic pedal it withholds ii, iii, V and vii and leaves I, IV and
    vi: the chords every tonic-pedal opening of the motion slice sets over its pedal (BWV 846, 860,
    861, 872, 865; the non-tonic chords there are half-bar passing chords -- prelude_break_plan.md
    S5.3 B1b)."""
    assert 1 <= degree <= _DIATONIC_STEPS, (
        f"a held degree must be a diatonic degree 1-7, got {degree!r}; fix the pedal recipe's degree")
    return frozenset(r for r in range(1, _DIATONIC_STEPS + 1)
                     if (degree - r) % _DIATONIC_STEPS not in _TRIAD_STEPS)  # lawcheck: L028 diatonic-degree wrap -- an identity, not a clock


def plan_phrased_progression(
    *, phrases: tuple[PhraseSpan, ...], rng: RngSource, opening_degree: int = _HOME_DEGREE,
    avoid: frozenset[int] = frozenset(), max_root_run: int = 2,
    held: "Mapping[int, int] | None" = None,
) -> tuple[int, ...]:
    """A whole body's root-degree progression, one degree per bar, as a sequence of PHRASES.

    Each phrase walks freely for its own length and then states its authored *close*. The walk
    STATE -- the current degree, the previous motion class, the previous signed motion, and the
    degree history `_forbidden_next` reads -- is carried straight through every phrase boundary.
    A boundary therefore injects a goal and nothing else: the next phrase opens wherever the last
    one closed and the fabric runs on, which is what keeps the seam from reading as a restart and
    is why the loop guard can still see an alternation that straddles two phrases.

    The one thing a boundary DOES reset is the key the class weights are read from: a phrase
    sounds in ONE key (`planner.phrase_plan` splits at every key-journey boundary for exactly
    this reason), so a step in the outgoing key is never scored as a third in the incoming one.

    *avoid* withholds degrees from the FREE bars of every phrase (the arch's tonic-withheld
    spin). It deliberately does not police the closes: a close is the phrase's authored identity,
    and a caller that withholds the tonic must choose closes that do not state it --
    `phrase_plan` is where that choice is made and asserted.

    A phrase shorter than its own close is all close, truncated from the FRONT so the final bar
    is kept. The returned tuple is exactly `sum(p.bars for p in phrases)` degrees long.

    *held* maps a body bar INDEX (0-based) to the degree the bass HOLDS there -- a pedal (the
    pedal-prelude opening, prelude_break_plan.md B1b). A free bar under it withholds
    `roots_without(degree)`. A close is authored and not drawn here, so `phrase_plan` draws a close
    landing on a held bar from the closes that keep the degree, and the finished walk is asserted
    against every held bar. None (the default) holds nothing and the walk is unchanged."""
    pedal: Mapping[int, int] = held if held is not None else {}
    assert phrases, "a phrased walk needs at least one phrase; an empty body has no harmony"
    assert 1 <= opening_degree <= 7, (
        f"opening degree {opening_degree} is not a diatonic degree; the grammar walks scale "
        f"degrees 1-7 in the span's local key, not pitch classes")
    assert opening_degree not in avoid, (
        f"the walk is asked to open on degree {opening_degree} and to withhold it; a phase "
        f"cannot both state and withhold its opening chord")
    degrees: list[int] = []
    degree: int = opening_degree
    prev_class: str = MOTION_SAME
    prev_signed: int | None = None
    for phrase in phrases:
        assert phrase.bars >= 1, (
            f"a phrase must have >= 1 bar, got {phrase.bars} in {phrase.key}; a zero-bar phrase "
            f"means the phrase fitting left a remainder it did not absorb")
        free: int = phrase.bars - len(phrase.close)
        # Advance THEN append, so the body's very first bar states `opening_degree` without a
        # draw and every later bar -- including the first bar after a close -- is a real grammar
        # step off what actually sounded. A one-phrase body therefore draws exactly as it did
        # before phrasing existed, which is what keeps `plan_grammar_progression` unchanged.
        for bar_in_phrase in range(free):
            if degrees:
                # The phrase's LAST free bar also looks ahead at the close it has to hand to; every
                # earlier bar only looks back. Two different questions, one law (`_violates_tail`).
                blocked: frozenset[int] = _forbidden_next(degrees, max_root_run=max_root_run)
                if len(degrees) in pedal:
                    blocked = blocked | roots_without(degree=pedal[len(degrees)])
                if bar_in_phrase == free - 1 and phrase.close:
                    blocked = blocked | frozenset(
                        d for d in range(1, 8)
                        if not _close_is_reachable(
                            degrees=degrees, candidate=d, close=phrase.close,
                            max_root_run=max_root_run))
                degree, prev_class, prev_signed = _next_degree(
                    degree=degree, key=phrase.key, prev_class=prev_class,
                    prev_signed=prev_signed, rng=rng, avoid=avoid | blocked)
            degrees.append(degree)
        close: tuple[int, ...] = phrase.close[max(0, -free):]
        degrees.extend(close)
        if close:
            degree = degrees[-1]
            prev_signed = (
                _signed_between(a=degrees[-2], b=degree, key=phrase.key)
                if len(degrees) >= 2 else None)
            prev_class = (
                motion_class(semitones=prev_signed) if prev_signed is not None else MOTION_SAME)
    off_pedal: list[tuple[int, int, int]] = [
        (i + 1, degrees[i], d) for i, d in sorted(pedal.items())
        if i < len(degrees) and degrees[i] in roots_without(degree=d)]
    assert not off_pedal, (
        f"the walk sets a chord without the held degree over its pedal at (body bar, root, held "
        f"degree) {off_pedal}: the opening degree or an authored close lands there. The phrase plan "
        f"must draw a close over a held bar from the closes that keep the degree "
        f"(phrase_plan.plan_phrases), and a body cannot open on a root its pedal lacks")
    return tuple(degrees)


def _signed_between(*, a: int, b: int, key: str) -> int:
    """The folded signed motion from degree *a* to degree *b* in *key* -- the same reading
    `_by_class` takes, so the state carried out of an authored close is the state the walk would
    have had if it had drawn that move itself."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    return _fold(pcs[b - 1] - pcs[a - 1])


def plan_grammar_progression(
    *, bars: int, key: str, rng: RngSource, opening_degree: int = _HOME_DEGREE,
    close: tuple[int, ...] = _TONIC_CLOSE, avoid: frozenset[int] = frozenset(),
    max_root_run: int = 2,
) -> tuple[int, ...]:
    """One span's root-degree progression -- the ONE-PHRASE case of `plan_phrased_progression`.

    Kept as the public shape for the callers whose span genuinely is a single phrase (a short
    figuration span, a caller with no phrase plan to walk), and because its endpoint contracts are
    what make the grammar a drop-in: the cadence handoff does not know the difference.

      ``(5, 1)`` -- the default and `plan_figuration_progression`'s existing contract: resolve
                    home, approached by its dominant, so the span hands to the cadence stamp with
                    no V -> IV retrogression into a self-prepared pre-dominant (#0053).
      ``(5,)``   -- the fortspinnung wheel, which must deliver V to the cadence and never present
                    the tonic as the terminal body bar (no premature resolution / double cadence).
      ``()``     -- a phase that closes nothing, e.g. the WTC arch's SPIN, which hands to a
                    dominant PEDAL rather than to a cadence.

    *avoid* withholds degrees for the phase's whole length (the arch's tonic-withheld spin)."""
    assert bars >= 1, f"a figuration span must have >= 1 bar, got {bars}"
    return plan_phrased_progression(
        phrases=(PhraseSpan(bars=bars, key=key, close=close),),
        rng=rng, opening_degree=opening_degree, avoid=avoid, max_root_run=max_root_run,
    )
