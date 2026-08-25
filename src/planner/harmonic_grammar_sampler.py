"""The root-motion SAMPLER and the literal-repeat run guards for the authored grammar walk.

Split from `harmonic_grammar` (M008): that module is the PHRASED orchestration (which phrases,
walked how, closing on what); this is the per-bar draw it calls and the run-cap guards that keep
the draw off the shapes the spun engine cannot render as music. Two cohesive halves of one grammar,
one importing the other, so neither module carries the whole.

The draw is an EXPLICIT authored sampler -- a class-transition table, a direction rule -- whose
numbers were measured, not fitted (`common.constants_harmonic_grammar`; the corpus-learning
postmortem forbids learning the structure statistically). The run guards express the literal-repeat
law once (A007) so the per-bar filter (`_forbidden_next`) and the close lookahead
(`_close_is_reachable`) cannot drift apart.

Determinism (A005): every draw comes from the injected `RngSource`; only the four methods it
declares are used -- `random()` is deliberately absent, so probabilities are integer tickets.
"""
from __future__ import annotations

from common.constants_harmonic_grammar import (
    MOTION_CLASS_BY_ABS,
    MOTION_CLASSES,
    MOTION_REVERSAL_P,
    ROOT_MOTION_TRANSITION,
)
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs

# Probability draws are integer tickets out of this many, because `RngSource` deliberately does
# not expose `random()`. Ten thousand resolves every measured probability to four places.
_DRAW_RESOLUTION: int = 10_000


def _fold(semitones: int) -> int:
    """A pitch-class interval folded into [-5, +6] -- the campaign's convention throughout. So
    +5 is up a fourth, which IS the descending-fifths direction, and the tritone lands on +6."""
    return ((semitones + 5) % 12) - 5  # lawcheck: L028 every term is semitones -- one unit, a fold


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
    whole length so the piece has somewhere to arrive (`constants_phase_bank_arch.STATIONS_SPIN`, "the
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


def _trailing_run(degrees: list[int]) -> int:
    """The length of the trailing run of one repeated root at the end of *degrees* (0 when empty,
    1 when the last root differs from the one before it)."""
    run: int = 0
    for d in reversed(degrees):
        if d != degrees[-1]:
            break
        run += 1
    return run


def _violates_tail(degrees: list[int], *, max_root_run: int) -> bool:
    """True when the LAST bars of *degrees* run one root past *max_root_run* bars, or turn a
    two-root alternation for the third time. The literal-repeat law expressed once, so the per-bar
    filter and the close lookahead below cannot drift apart (A007).

    *max_root_run* is the longest run of ONE root the body admits. ``2`` is the shared default and
    Bach's own tail (`_forbidden_next`); ``1`` forbids any two identical adjacent roots and is the
    device-schedule body's contract (operator 2026-08-16): a static root there renders as a
    literally identical BAR, because the spun figure re-seats to the same chord root and its
    rotation resets each bar -- so a repeated chord is a repeated bar, which no develop mode can
    vary (the figure has no cross-bar reach; only the moving harmony does)."""
    if _trailing_run(degrees) > max_root_run:
        return True
    return (
        len(degrees) >= 5
        and degrees[-1] == degrees[-3] == degrees[-5]
        and degrees[-2] == degrees[-4]
        and degrees[-1] != degrees[-2]
    )


def _close_is_reachable(
    *, degrees: list[int], candidate: int, close: tuple[int, ...], max_root_run: int,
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
    if _violates_tail(trial, max_root_run=max_root_run):
        return False
    for degree in close:
        trial = trial + [degree]
        if _violates_tail(trial, max_root_run=max_root_run):
            return False
    return True


def _forbidden_next(degrees: list[int], *, max_root_run: int) -> frozenset[int]:
    """The degrees the next bar may not take: the current root once its run reaches *max_root_run*
    (so the run cannot exceed the cap), and the degree that would turn a two-root alternation a
    third time. Two shapes the engine cannot render as music, refused upstream where the constraint
    belongs (D010/D002/D008) rather than repaired afterwards.

    **Why a run cap at all.** The spun families tile ONE invariant cell per chord and the figure
    re-seats to the chord root each bar, so a repeated root renders as a literally identical BAR
    and an alternation (A-B-A-B) as literally alternating bars. The direction rule reverses a
    repeated class most of the time (step 0.569, fifth 0.557), which on an independent per-bar draw
    closes a 2-cycle -- three reversals give A-B-A-B-A-B at better than one in six. Measured on
    `wtc_prelude`: 12 hard `literal_repeat` faults over the 18-piece sweep, every one an
    A-B-A-B-A-B span (C/1002 bars 18-23 = roots 5,6,5,6,5,6). The alternation guard is unconditional.

    **Why *max_root_run* is a knob, not a constant.** In Bach a repeated root is harmless because
    his figure VARIES over it -- prolongation is first-class (`same->same` 0.184, the `0,0` bigram
    0.0266) -- so the shared default is ``2``: two bars on one root are reachable, only the third is
    refused, and the third is already the tail of Bach's own distribution. But the device-schedule
    body cannot borrow that: it has no figure variation over a held root (the develop modes shape
    only WITHIN a bar; cross-bar motion is the moving harmony's alone), so even TWO identical roots
    are two identical bars there. That body passes ``max_root_run=1`` (operator 2026-08-16): the
    harmony must move every bar, so the surface moves with it. The cost is the loss of mined
    prolongation on that one genre-path -- a deliberate operator override of the corpus, made
    because the alternative (re-voicing a held chord in the figure) was set aside."""
    blocked: set[int] = set()
    if degrees and _trailing_run(degrees) >= max_root_run:
        blocked.add(degrees[-1])                 # no run past the cap
    if len(degrees) >= 4 and degrees[-1] == degrees[-3] and degrees[-2] == degrees[-4]:
        blocked.add(degrees[-2])                 # no third turn of an alternation
    return frozenset(blocked)
