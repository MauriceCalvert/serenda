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
"""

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
_TONIC_CLOSE: tuple[int, ...] = (_DOMINANT_DEGREE, _HOME_DEGREE)
# The fortspinnung wheel's close: it delivers V to the cadence stamp and never stands on the tonic
# as the terminal body bar (design 4.1, no premature resolution / double cadence).
DOMINANT_CLOSE: tuple[int, ...] = (_DOMINANT_DEGREE,)
# A phase that closes nothing and hands to a pedal rather than a cadence (the WTC arch's SPIN).
OPEN_CLOSE: tuple[int, ...] = ()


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


def plan_grammar_progression(
    *, bars: int, key: str, rng: RngSource, opening_degree: int = _HOME_DEGREE,
    close: tuple[int, ...] = _TONIC_CLOSE, avoid: frozenset[int] = frozenset(),
) -> tuple[int, ...]:
    """One span's root-degree progression, one degree per bar, walked by the grammar.

    A drop-in for `progression_planner.plan_figuration_progression`, `plan_prelude_arc`,
    `prelude_arch`'s tiled stations and `fortspinnung_layout`'s wheel: same shape, same endpoint
    contracts, different interior. The interior is the whole point.

    *close* is the phase's authored ENDING, appended verbatim after the walk, because the three
    paths do not close alike and each contract is load-bearing:

      ``(5, 1)`` -- the default and `plan_figuration_progression`'s existing contract: resolve
                    home, approached by its dominant, so the span hands to the cadence stamp with
                    no V -> IV retrogression into a self-prepared pre-dominant (#0053).
      ``(5,)``   -- the fortspinnung wheel, which must deliver V to the cadence and never present
                    the tonic as the terminal body bar (no premature resolution / double cadence).
      ``()``     -- a phase that closes nothing, e.g. the WTC arch's SPIN, which hands to a
                    dominant PEDAL rather than to a cadence.

    *avoid* withholds degrees for the phase's whole length (the arch's tonic-withheld spin).

    A span shorter than its own close is all close -- there is no room to walk, and truncating the
    contract from the FRONT keeps the final bar, which is the bar that matters."""
    assert bars >= 1, f"a figuration span must have >= 1 bar, got {bars}"
    assert 1 <= opening_degree <= 7, (
        f"opening degree {opening_degree} is not a diatonic degree; the grammar walks scale "
        f"degrees 1-7 in the span's local key, not pitch classes")
    assert opening_degree not in avoid, (
        f"the walk is asked to open on degree {opening_degree} and to withhold it; a phase "
        f"cannot both state and withhold its opening chord")
    if bars <= len(close):
        return close[len(close) - bars:]
    degrees: list[int] = [opening_degree]
    prev_class: str = MOTION_SAME
    prev_signed: int | None = None
    for _bar in range(bars - len(close) - 1):
        nxt, prev_class, prev_signed = _next_degree(
            degree=degrees[-1], key=key, prev_class=prev_class,
            prev_signed=prev_signed, rng=rng, avoid=avoid | _closing_a_loop(degrees))
        degrees.append(nxt)
    return tuple(degrees) + close
