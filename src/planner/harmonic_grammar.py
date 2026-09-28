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

The walk opens on the tonic and ends on its caller's terminal contract: by default (5, 1), exactly
as `progression_planner` anchors its cycle, so the span hands cleanly to the cadence stamp (#0053).
The device-schedule body does not take that default (#0527): its last bars SOUND what later passes
fix -- the final dominant prep's V/V then V, or the pre-cadence gather's V7 ... I arc -- so it passes
`OPEN_CLOSE` and states those bars as fixed roots (`composition_model.device_schedule_sounding_roots`),
and the walk plans every other bar against them.

**The walk is PHRASED.** `plan_phrased_progression` walks a whole body as a sequence of
`PhraseSpan`s, each ending on its own authored close, with the walk state -- the root that sounded
(a pitch class, so a key seam compares what sounds, #0527), the previous class, the previous signed
motion and the whole history of root sets the loop guard reads -- carried straight THROUGH every
phrase boundary. That continuity is the point: a phrase boundary injects a GOAL, it does not reset
the fabric. `plan_grammar_progression` is the one-phrase case of it, so there is one walker and not
two (A002). Which phrases a body gets -- how long, in which
key, closing how -- is `planner.phrase_plan`'s decision, not this module's.
"""

from dataclasses import dataclass, field
from typing import Mapping

from common.constants_harmonic_grammar import MOTION_SAME
from planner.fixed_roots import FixedRoot, approach_admits, legal_after, root_set
from planner.harmonic_grammar_sampler import (
    _fold,
    _next_degree,
    motion_class,
)
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs

# The literal-repeat law reads at most the last five roots (the alternation's A-B-A-B-A): the state a walk's
# completion check memoises on (`_completes`), widened for a run cap that reads further back.
_LAW_REACH: int = 5
# The degree the walk opens on, and the default authored close: resolve home, approached by its
# dominant. Not a tuning choice -- it is `progression_planner`'s existing endpoint contract, kept
# identical so the cadence handoff is unchanged by this module.
_HOME_DEGREE: int = 1
_DOMINANT_DEGREE: int = 5
# The default authored close, and the body-terminal contract of a caller whose last walked bar hands
# to the shared cadence stamp. The device-schedule body is not one since #0527: it passes OPEN_CLOSE
# and states the tail that sounds as fixed roots, (5, 1) only where neither the final prep nor the
# gather sounds it. Public because `planner.phrase_plan` states a terminal contract as the LAST
# phrase's close and the three terminal contracts must be named in one place, not re-spelled per model.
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


def plan_phrased_progression(
    *, phrases: tuple[PhraseSpan, ...], rng: RngSource, opening_degree: int = _HOME_DEGREE,
    avoid: frozenset[int] = frozenset(), max_root_run: int = 2,
    fixed: Mapping[int, FixedRoot] | None = None,
) -> tuple[int, ...]:
    """A whole body's root-degree progression, one degree per bar, as a sequence of PHRASES.

    Each phrase walks freely for its own length and then states its authored *close*. The walk
    STATE -- the root that sounded, the previous motion class and signed motion, and the history of
    roots the literal-repeat law reads -- is carried straight through every phrase boundary. A
    boundary therefore injects a goal and nothing else: the next phrase opens wherever the last one
    closed and the fabric runs on, which is what keeps the seam from reading as a restart and is why
    the loop guard can still see an alternation that straddles two phrases.

    The state is carried as what SOUNDED, in pitch classes (#0527): each phrase's degrees are degrees of
    its own key, so a walk that carried a raw degree across a key seam compared two keys' numbers (two
    phrases meeting on one pitch class passed as different degrees) and scored the first move after the
    seam from the old degree re-read in the new scale. Inside one key the two readings are identical, so
    a single-key walk draws exactly what it drew in degrees.

    *fixed* maps a body bar (0-based) to a root the walk does not draw -- a later pass fixes it (the
    final prep, a seam pivot, the gather) or the caller states it as its terminal contract. It overrides
    whatever the phrase plan puts on that bar, close or free, and is stated in that bar's key. Every free
    bar that precedes a run of stated roots (the closes of phrases with no free bar and the fixed roots,
    across phrase boundaries) draws only a root that run can legally follow (`fixed_roots.legal_after`),
    the run's approach law (the final V/V's) included. That the stated roots are legal among themselves
    is the phrase plan's contract (`planner.phrase_plan`), not this walk's.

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
    walk: _Walk = _Walk(
        slots=_slots(phrases=phrases, fixed=fixed or {}), max_root_run=max_root_run, avoid=avoid)
    degrees: list[int] = []
    roots: list[frozenset[int]] = []
    from_pc: int | None = None
    prev_class: str = MOTION_SAME
    prev_signed: int | None = None
    for i, (key, stated) in enumerate(walk.slots):
        # Advance THEN append, so the body's very first bar states `opening_degree` without a draw
        # and every later free bar is a real grammar step off what actually sounded. A one-phrase
        # body therefore draws exactly as it did before phrasing existed.
        if stated is None and from_pc is not None:
            degree, prev_class, prev_signed = _next_degree(
                from_pc=from_pc, key=key, prev_class=prev_class, prev_signed=prev_signed, rng=rng,
                avoid=avoid | _blocked(walk=walk, roots=roots, i=i))
        else:
            degree = opening_degree if stated is None else stated.degree
            if from_pc is not None:
                prev_signed = _fold(natural_scale_pcs(key=key)[degree - 1] - from_pc)
                prev_class = motion_class(semitones=prev_signed)
        degrees.append(degree)
        from_pc = natural_scale_pcs(key=key)[degree - 1]
        roots = _after(roots=roots, root=stated or FixedRoot(key=key, degree=degree))
    return tuple(degrees)


def _slots(
    *, phrases: tuple[PhraseSpan, ...], fixed: Mapping[int, FixedRoot],
) -> list[tuple[str, FixedRoot | None]]:
    """Each body bar as (its key, the root stated on it or None where the walk draws): a phrase's free
    bars, then its close truncated from the FRONT, every *fixed* root overriding the bar it names."""
    out: list[tuple[str, FixedRoot | None]] = []
    for phrase in phrases:
        assert phrase.bars >= 1, (
            f"a phrase must have >= 1 bar, got {phrase.bars} in {phrase.key}; a zero-bar phrase "
            f"means the phrase fitting left a remainder it did not absorb")
        free: int = phrase.bars - len(phrase.close)
        out.extend((phrase.key, None) for _ in range(free))
        out.extend((phrase.key, FixedRoot(key=phrase.key, degree=d))
                   for d in phrase.close[max(0, -free):])
    assert all(0 <= bar < len(out) for bar in fixed), (
        f"fixed roots name bars {sorted(fixed)} outside the {len(out)}-bar body")
    for bar, root in fixed.items():
        assert root.key == out[bar][0], (
            f"body bar {bar} sounds in {out[bar][0]} but its fixed root is stated in {root.key}: a fixed "
            f"root is a degree of the key its bar is spelled in, or the walk and the grid read two keys")
        out[bar] = (root.key, root)
    return out


@dataclass(frozen=True)
class _Walk:
    """One walk's fixed context: its bars as (key, stated root or None), its run cap, the degrees its free
    bars withhold, and the memo of which (bar, recent roots) states can still be walked to the end."""

    slots: list[tuple[str, FixedRoot | None]]
    max_root_run: int
    avoid: frozenset[int]
    memo: dict[tuple[int, tuple[frozenset[int], ...]], bool] = field(default_factory=dict)


def _blocked(*, walk: _Walk, roots: list[frozenset[int]], i: int) -> frozenset[int]:
    """The degrees free bar *i* may not draw: any whose root the literal-repeat law forbids after *roots*,
    any the next bar's approach law refuses, and any that leaves a LATER bar no legal root at all. A walk
    that looked ahead only into the stated run on the next bar painted itself into a corner: in a minor
    home the final approach admits two roots (i, III), and the free bar two before it could draw one
    while the repeat and alternation laws took the other (#0527). Asserts that a degree remains."""
    key: str = walk.slots[i][0]
    blocked: frozenset[int] = frozenset(
        d for d in range(1, 8)
        if d not in walk.avoid and not _sounds(walk=walk, roots=roots, root=FixedRoot(key=key, degree=d), i=i))
    assert len(blocked | walk.avoid) < 7, (
        f"no root of {key} may stand on body bar {i}: every degree repeats a root, turns an alternation, "
        f"breaks the next bar's approach law or leaves a later bar no legal chord. The roots stated around "
        f"it leave the walk no way through -- the phrase plan must not place them so")
    return blocked


def _sounds(*, walk: _Walk, roots: list[frozenset[int]], root: FixedRoot, i: int) -> bool:
    """Whether *root* may sound on bar *i* after *roots* -- the literal-repeat law, the approach of a stated
    root on the next bar -- and leave every later bar a legal root."""
    nxt: FixedRoot | None = walk.slots[i + 1][1] if i + 1 < len(walk.slots) else None
    if not legal_after(history=roots, run=[root], max_root_run=walk.max_root_run):
        return False
    if nxt is not None and nxt.approach is not None and not approach_admits(
            approach=nxt.approach, key=root.key, degree=root.degree):
        return False
    return _completes(walk=walk, roots=_after(roots=roots, root=root), i=i + 1)


def _completes(*, walk: _Walk, roots: list[frozenset[int]], i: int) -> bool:
    """Whether bars *i*.. can all still sound legally after *roots*. The laws read only the last few roots
    (`_LAW_REACH`), so (bar, those roots) is the whole state and the answer is memoised on it."""
    if i == len(walk.slots):
        return True
    state: tuple[int, tuple[frozenset[int], ...]] = (
        i, tuple(roots[-max(_LAW_REACH, walk.max_root_run + 1):]))
    if state not in walk.memo:
        key, stated = walk.slots[i]
        options: list[FixedRoot] = [stated] if stated is not None else [
            FixedRoot(key=key, degree=d) for d in range(1, 8) if d not in walk.avoid]
        walk.memo[state] = any(_sounds(walk=walk, roots=roots, root=r, i=i) for r in options)
    return walk.memo[state]


def _after(*, roots: list[frozenset[int]], root: FixedRoot) -> list[frozenset[int]]:
    """*roots* with *root* sounded after them: its root set appended, unless it is an authored hold of the
    root before (the gather's later V7), which the run law does not count."""
    here: frozenset[int] = root_set(key=root.key, degree=root.degree)
    return roots if root.hold and roots and roots[-1] & here else [*roots, here]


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
