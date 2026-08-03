"""The authored bar-to-bar root-motion grammar -- what replaces the descending-fifths cycle.

`device_isa.next_progression` walked one shared `_FIFTHS_CYCLE` cursor for every spun span of
every device-schedule prelude, unbroken across span boundaries. Measured, that path takes a fifth
on 0.657 of barlines against Bach's 0.187, and its mean consecutive-circle run is 10.71 bars
against his 1.39 -- our AVERAGE chain is twice his longest WTC chain, which is a difference of
kind rather than degree (harmonic_grammar_campaign.md section 1.1).

This module walks the same span with a grammar instead of a cycle. It is an EXPLICIT authored
sampler -- a class-transition table, a direction rule and two endpoint anchors, all readable and
all arguable -- whose numbers were measured rather than invented (`common.constants_harmonic_
grammar`). That is the project's method; learning the structure statistically is the thing the
corpus-learning postmortem forbids, and nothing here is fitted.

Three rules, in the order they bite:

1. **The class comes from the PREVIOUS class**, not from the marginal. P(step | step) = 0.474
   against P(fifth | fifth) = 0.239: a step fabric is self-sustaining in Bach and a fifth fabric
   is not, so the marginal falls out of the transitions rather than being imposed per bar.
2. **A repeated class usually REVERSES direction** (step 0.569, fifth 0.557). Bach's step motion
   is a neighbour, not a walk, and this is the mechanism behind his short circle runs -- he does
   not stop a fifths chain, he turns it round. Without this rule the marginal can be hit exactly
   and the result still sounds like a sequence.
3. **The walk is tonic-anchored at both ends**, exactly as `progression_planner` already anchors
   its cycle: the last bar resolves home so the span hands cleanly to the cadence stamp with no
   V -> IV retrogression into a self-prepared pre-dominant (#0053), and the penultimate bar is the
   dominant so the close is a real V -> I.

The circle of fifths is NOT removed -- it is demoted from fabric to incident. Rule 1 still emits
fifth chains (P(fifth | fifth) = 0.239, halved again by rule 2's reversal), which is how Bach's
own mean run of 1.39 arises. Where a genre wants a DECLARED circle device the ear has approved --
the circle-of-fifths minuet (@9b97c8c) and the fortspinnung wheel (@828de47) -- it keeps its own
authored station constants and never reaches this module.

Determinism (A005): every draw comes from the injected planner `RngSource`; the executor never
sees one. Only the four methods `RngSource` declares are used -- `random()` is deliberately absent
from that Protocol, so probabilities are drawn as integer tickets.

**The walk is PHRASED.** `plan_phrased_progression` walks a whole body as a sequence of
`PhraseSpan`s, each ending on its own authored close, with the walk state -- the degree, the
previous class, the previous signed motion and the whole degree history the loop guard reads --
carried straight THROUGH every phrase boundary. That continuity is the point: a phrase boundary
injects a GOAL, it does not reset the fabric. `plan_grammar_progression` is the one-phrase case of
it, so there is one walker and not two (A002). Which phrases a body gets -- how long, in which
key, closing how -- is `planner.phrase_plan`'s decision, not this module's.
"""

from dataclasses import dataclass

from common.constants_harmonic_grammar import (
    MOTION_CLASS_BY_ABS,
    MOTION_CLASSES,
    MOTION_REVERSAL_P,
    MOTION_SAME,
    ROOT_MOTION_TRANSITION,
)
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs

# Probability draws are integer tickets out of this many, because `RngSource` deliberately does
# not expose `random()` (see rng.py: its only caller is the out-of-scope subject engine). Ten
# thousand resolves every measured probability to four places, which is finer than any of them.
_DRAW_RESOLUTION: int = 10_000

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


def _fold(semitones: int) -> int:
    """A pitch-class interval folded into [-5, +6] -- the campaign's convention throughout. So
    +5 is up a fourth, which IS the descending-fifths direction, and the tritone lands on +6."""
    return ((semitones + 5) % 12) - 5


def motion_class(*, semitones: int) -> str:
    """The motion class of a root interval: same / step / third / fifth / tritone. The one place
    the class vocabulary is applied, so the grammar, the checks and the sweep cannot disagree."""
    return MOTION_CLASS_BY_ABS[abs(_fold(semitones))]


def _weighted_pick(*, options: list[tuple[str, float]], rng: RngSource) -> str:
    """One class drawn from *options*, renormalised over the classes offered.

    Renormalising is not a fallback (L021) -- it is conditioning on the support. A diatonic
    degree does not reach every class: from the tonic there is no tritone at all, while from
    degree 4 there is exactly one (4 -> 7). Drawing from the full table and discarding misses
    would silently bias toward whichever degrees happen to be rich, so the draw is over what this
    degree actually offers."""
    total: float = sum(w for _o, w in options)
    assert total > 0.0, (
        f"no motion class is reachable from this degree: {options}. Every diatonic degree reaches "
        f"at least 'same', so an empty support means the scale table is wrong, not the grammar."
    )
    ticket: int = rng.randrange(_DRAW_RESOLUTION)
    cumulative: float = 0.0
    for option, weight in options:
        cumulative += weight / total
        if ticket < cumulative * _DRAW_RESOLUTION:
            return option
    return options[-1][0]


def _by_class(
    *, degree: int, key: str, avoid: frozenset[int] = frozenset(),
) -> dict[str, list[tuple[int, int]]]:
    """Every diatonic degree reachable from *degree*, as (next degree, signed motion), grouped by
    motion class. Deterministic order (degrees ascending) so the draw is reproducible.

    *avoid* removes degrees the phase forbids -- the WTC arch's SPIN withholds the TONIC for its
    whole length so the piece has somewhere to arrive (`constants_prelude.STATIONS_SPIN`, "the
    tonic withheld"). Withholding is a structural contract of the phase, not a fabric statistic,
    so it filters the candidate set rather than reweighting it."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    out: dict[str, list[tuple[int, int]]] = {}
    for nxt in range(1, 8):
        if nxt in avoid:
            continue
        signed: int = _fold(pcs[nxt - 1] - pcs[degree - 1])
        out.setdefault(motion_class(semitones=signed), []).append((nxt, signed))
    return out


def _pick_direction(
    *, cands: list[tuple[int, int]], prev_signed: int | None, cls: str, rng: RngSource,
) -> tuple[int, int]:
    """One candidate from *cands*, honouring the measured reversal preference when this move
    repeats the previous move's class. Where the class is not repeated, or where the scale offers
    only one direction, the choice is free among what is there."""
    if prev_signed is None or motion_class(semitones=prev_signed) != cls:
        return rng.choice(cands)
    reversing: list[tuple[int, int]] = [c for c in cands if c[1] * prev_signed < 0]
    continuing: list[tuple[int, int]] = [c for c in cands if c[1] * prev_signed > 0]
    if not reversing or not continuing:
        return rng.choice(cands)
    ticket: int = rng.randrange(_DRAW_RESOLUTION)
    reverse: bool = ticket < MOTION_REVERSAL_P[cls] * _DRAW_RESOLUTION
    return rng.choice(reversing if reverse else continuing)


def _next_degree(
    *, degree: int, key: str, prev_class: str, prev_signed: int | None, rng: RngSource,
    avoid: frozenset[int] = frozenset(),
) -> tuple[int, str, int]:
    """The next root degree, its motion class and its signed motion: draw the class from the
    previous class's row, then the direction within it."""
    by_class: dict[str, list[tuple[int, int]]] = _by_class(
        degree=degree, key=key, avoid=avoid)
    weights: dict[str, float] = ROOT_MOTION_TRANSITION[prev_class]
    cls: str = _weighted_pick(
        options=[(c, weights[c]) for c in MOTION_CLASSES if c in by_class], rng=rng)
    nxt, signed = _pick_direction(
        cands=by_class[cls], prev_signed=prev_signed, cls=cls, rng=rng)
    return nxt, cls, signed


def _violates_tail(degrees: list[int]) -> bool:
    """True when the LAST bars of *degrees* state one root three times running, or turn a
    two-root alternation for the third time. The literal-repeat law expressed once, so the per-bar
    filter and the close lookahead below cannot drift apart (A007)."""
    if len(degrees) >= 3 and degrees[-1] == degrees[-2] == degrees[-3]:
        return True
    return (
        len(degrees) >= 5
        and degrees[-1] == degrees[-3] == degrees[-5]
        and degrees[-2] == degrees[-4]
        and degrees[-1] != degrees[-2]
    )


def _close_is_reachable(
    *, degrees: list[int], candidate: int, close: tuple[int, ...],
) -> bool:
    """True when taking *candidate* as the phrase's last free bar still lets its authored *close*
    be stated without breaking the literal-repeat law.

    A close is appended VERBATIM -- it is the phrase's identity and the generator does not get to
    edit it -- so the only place the collision can be avoided is the bar before it. Without this
    lookahead a phrase closing on the dominant, followed by a free bar that legally restates the
    dominant, followed by a `5 -> 1` close, states the dominant three times running: measured on
    seed 1007, bars 16-18. The spun families tile one invariant cell per chord, so that is three
    identical bars and a hard fault (D010: refuse to CONSTRUCT what the checker hard-rejects,
    upstream where the constraint belongs, D002/D008)."""
    trial: list[int] = degrees + [candidate]
    if _violates_tail(trial):
        return False
    for degree in close:
        trial = trial + [degree]
        if _violates_tail(trial):
            return False
    return True


def _closing_a_loop(degrees: list[int]) -> frozenset[int]:
    """The degree that would repeat a root pattern once too often, or nothing. Two shapes:
    A-A-A (a third bar on one root) and A-B-A-B-A (a third turn of an alternation).

    The direction rule reverses a repeated class most of the time (step 0.569, fifth 0.557),
    which is right -- Bach's step motion is a neighbour and `+1,-1` / `+2,-2` are two of his four
    commonest bigrams. Applied as an independent draw per bar it also closes a 2-CYCLE: three
    reversals in a row give A-B-A-B-A-B at better than one chance in six.

    In Bach that is harmless because his figure varies over a repeated root. In THIS engine it is
    a hard fault: the spun families tile ONE invariant cell per chord, so an alternating root
    pattern renders as literally the same bars, and a cell repeated three times is an error by
    operator ruling (the literal-repeat law). Measured on `wtc_prelude`: 12 hard `literal_repeat`
    faults over the 18-piece sweep, every one an A-B-A-B-A-B span -- C/1002 bars 18-23 are roots
    (5, 6, 5, 6, 5, 6).

    So the generator refuses to CONSTRUCT what the checker hard-rejects (D010), and it refuses it
    upstream where the constraint belongs rather than repairing the notes afterwards (D002, D008).
    The cost is a truncation of the tail of each distribution and nothing else. TWO bars on one
    root stay reachable -- `0,0` is Bach's commonest bigram (0.0266) and prolongation is
    first-class at 0.147 -- and two full turns of an alternation stay reachable, which is more
    than the corpus shows at any single bigram. Only the third is refused, and the third is
    exactly where our engine stops being able to render it as music: `same -> same` is 0.184, so
    a run of three identical roots is already the tail of Bach's own distribution."""
    if len(degrees) >= 2 and degrees[-1] == degrees[-2]:
        return frozenset({degrees[-1]})          # no third bar on one root
    if len(degrees) < 4:
        return frozenset()
    if degrees[-1] == degrees[-3] and degrees[-2] == degrees[-4]:
        return frozenset({degrees[-2]})          # no third turn of an alternation
    return frozenset()


def plan_phrased_progression(
    *, phrases: tuple[PhraseSpan, ...], rng: RngSource, opening_degree: int = _HOME_DEGREE,
    avoid: frozenset[int] = frozenset(),
) -> tuple[int, ...]:
    """A whole body's root-degree progression, one degree per bar, as a sequence of PHRASES.

    Each phrase walks freely for its own length and then states its authored *close*. The walk
    STATE -- the current degree, the previous motion class, the previous signed motion, and the
    degree history `_closing_a_loop` reads -- is carried straight through every phrase boundary.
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
    is kept. The returned tuple is exactly `sum(p.bars for p in phrases)` degrees long."""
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
                blocked: frozenset[int] = _closing_a_loop(degrees)
                if bar_in_phrase == free - 1 and phrase.close:
                    blocked = blocked | frozenset(
                        d for d in range(1, 8)
                        if not _close_is_reachable(
                            degrees=degrees, candidate=d, close=phrase.close))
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
        rng=rng, opening_degree=opening_degree, avoid=avoid,
    )
