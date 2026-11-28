"""The root-motion SAMPLER and the literal-repeat run guards for the authored grammar walk.

Split from `harmonic_grammar` (M008): that module is the PHRASED orchestration (which phrases,
walked how, closing on what); this is the per-bar draw it calls and the run-cap guards that keep
the draw off the shapes the spun engine cannot render as music. Two cohesive halves of one grammar,
one importing the other, so neither module carries the whole.

The draw is an EXPLICIT authored sampler -- a class-transition table, a direction rule -- whose
numbers were measured, not fitted (`common.constants_harmonic_grammar`; the corpus-learning
postmortem forbids learning the structure statistically). The run guards express the literal-repeat
law once (`_violates_tail`, A007) so the walk's per-bar filter
(`planner.harmonic_grammar._blocked`) and the fixed-run lookahead (`planner.fixed_roots.legal_after`)
cannot drift apart. They read each bar as its ROOT SET in pitch classes (#0527), so they judge what
sounds across a key seam.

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
from planner.harmonic_degree_weights import choose, mean_weight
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
    *, from_pc: int, key: str, avoid: frozenset[int] = frozenset(),
) -> dict[str, list[tuple[int, int]]]:
    """Every diatonic degree reachable from the root pitch class *from_pc*, as (next degree, signed
    motion), grouped by motion class. Deterministic order (degrees ascending) so the draw is reproducible.

    The move is scored from the pitch class that SOUNDED, not from a degree: across a key seam the
    previous root is a degree of the OUTGOING key, and re-reading that number in the incoming scale
    scored a step as a fifth (#0527). Inside one key the two readings are the same number.

    *avoid* removes degrees the phase forbids -- the WTC arch's SPIN withholds the TONIC for its
    whole length so the piece has somewhere to arrive (`constants_phase_bank_arch.STATIONS_SPIN`, "the
    tonic withheld"). Withholding is a structural contract of the phase, not a fabric statistic,
    so it filters the candidate set rather than reweighting it."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    out: dict[str, list[tuple[int, int]]] = {}
    for nxt in range(1, 8):
        if nxt in avoid:
            continue
        signed: int = _fold(pcs[nxt - 1] - from_pc)
        out.setdefault(motion_class(semitones=signed), []).append((nxt, signed))
    return out


def _pick_direction(
    *, cands: list[tuple[int, int]], prev_signed: int | None, cls: str, rng: RngSource, key: str,
) -> tuple[int, int]:
    """One candidate from *cands*, honouring the measured reversal preference when this move
    repeats the previous move's class. Where the class is not repeated, or where the scale offers
    only one direction, the choice is free among what is there -- by degree weight
    (`planner.harmonic_degree_weights`: the minor key's major triads are a cost)."""
    if prev_signed is None or motion_class(semitones=prev_signed) != cls:
        return choose(cands=cands, key=key, rng=rng)
    reversing: list[tuple[int, int]] = [c for c in cands if c[1] * prev_signed < 0]
    continuing: list[tuple[int, int]] = [c for c in cands if c[1] * prev_signed > 0]
    if not reversing or not continuing:
        return choose(cands=cands, key=key, rng=rng)
    ticket: int = rng.randrange(_DRAW_RESOLUTION)
    reverse: bool = ticket < MOTION_REVERSAL_P[cls] * _DRAW_RESOLUTION
    return choose(cands=reversing if reverse else continuing, key=key, rng=rng)


def _next_degree(
    *, from_pc: int, key: str, prev_class: str, prev_signed: int | None, rng: RngSource,
    avoid: frozenset[int] = frozenset(),
) -> tuple[int, str, int]:
    """The next root degree of *key*, its motion class and its signed motion from the root pitch class
    *from_pc*: draw the class from the previous class's row, then the direction within it."""
    by_class: dict[str, list[tuple[int, int]]] = _by_class(
        from_pc=from_pc, key=key, avoid=avoid)
    weights: dict[str, float] = ROOT_MOTION_TRANSITION[prev_class]
    # A class is as likely as its measured weight times the mean weight of the degrees it reaches, so a class that
    # only reaches a subdued degree (the minor key's III or VI) is itself subdued.
    cls: str = _weighted_pick(
        options=[(c, weights[c] * mean_weight(key=key, degrees=[d for d, _s in by_class[c]]))
                 for c in MOTION_CLASSES if c in by_class], rng=rng)
    nxt, signed = _pick_direction(
        cands=by_class[cls], prev_signed=prev_signed, cls=cls, rng=rng, key=key)
    return nxt, cls, signed


def _trailing_run(roots: list[frozenset[int]]) -> int:
    """The length of the trailing run of one root at the end of *roots* (0 when empty, 1 when the last
    bar shares no root with the bar before it). Each bar is its ROOT SET (`planner.fixed_roots.root_set`):
    two bars are one root when their sets meet. Inside one key two sets are equal or disjoint, so this
    is exactly the old comparison of degrees."""
    run: int = 0
    for r in reversed(roots):
        if not r & roots[-1]:
            break
        run += 1
    return run


def _alternates_thrice(roots: list[frozenset[int]]) -> bool:
    """Whether the last five bars of *roots* turn a two-root alternation for the third time
    (A-B-A-B-A): bars two apart share a root and the last two share none."""
    tail: list[frozenset[int]] = roots[-5:]
    return (len(tail) == 5 and all(tail[i] & tail[i + 2] for i in range(3))
            and not tail[-1] & tail[-2])


def _violates_tail(roots: list[frozenset[int]], *, max_root_run: int) -> bool:
    """True when the LAST bars of *roots* run one root past *max_root_run* bars, or turn a
    two-root alternation for the third time (A-B-A-B-A). The literal-repeat law expressed once, so
    the walk's per-bar filter (`planner.harmonic_grammar._blocked`) and the fixed-run lookahead
    (`planner.fixed_roots.legal_after`) cannot drift apart (A007). Two shapes the engine cannot
    render as music, refused upstream where the constraint belongs (D010/D002/D008) rather than
    repaired afterwards. The law reads what SOUNDS (#0527): roots in pitch classes, across every key
    seam.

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
    return _trailing_run(roots) > max_root_run or _alternates_thrice(roots)
