"""The PHRASE plan: a body's harmony as a sequence of phrases, each closing in a named key with
a named close.

The harmonic-grammar campaign rebuilt the FABRIC and stopped there. Its section 4 target has two
halves -- "a sequence of PHRASES, each closing in a named key with a named cadence type. Between
the closes the roots move mostly by step and third" -- and only the second half was built. The
result is a piece whose harmony moves correctly bar to bar and never departs or returns: the whole
body is ONE grammar walk from the tonic with ONE close at the very end, so nothing is established
and nothing can be left. That is the read of the operator's verdict on the audition, *"certainly
not boring, they are lively but not quite Bach"*.

This module is the missing half. It sits between the KEY journey (which says which key a bar is
in) and the root walk (which says what the roots do bar to bar), and it decides the one thing
neither of them could: **where the harmony arrives.**

## What a close is here, and why it is not a cadence stamp

Law D017 permits interior cadences "only where idiomatic or called for", requires every one to be
"light: barely audible and not breaking the flow", and forbids the "routine phrase-stamp". A
phrase close in this module is therefore NOT a `CadenceSpec` -- no template, no tells, no bars
taken out of the figuration, nothing added to the surface at all. It is a pair of root degrees at
the end of the phrase, and everything that makes it audible is machinery that already exists:

* an authentic close is a degree-5 slot resolving down a fifth into a tonic-function slot, which
  `harmonic_planner_resolve._should_force_dominant` upgrades to a TRUE dominant -- so the raised
  leading tone arrives with no decoration and no help. Since L010's amendment (2026-09-22, #0411)
  a degree-5 slot in a MINOR local key is upgraded whether or not it resolves, so in minor the
  leading tone is no longer what distinguishes the close from the slots around it -- the ROOT
  motion is;
* a `2 -> 5` close blooms a secondary dominant through
  `harmonic_planner_dominant._apply_sequence_applied_dominants` on the device-schedule path.

The running surface spins straight through both. That is exactly D017's "elided or covered so the
running surface spins on", reached by not writing the halt in the first place.

## The three rules

1. **A phrase never straddles a key boundary.** Key regions are cut first and phrases are fitted
   inside them. This is not tidiness: the figuration bar's harmony is keyed by `key_at_bar`
   (`harmonic_planner_lines._figuration_bar_proto`), so a close whose two degrees fell either
   side of a key change would be spelled in two different keys and would not be a close at all.
   It is also what lets the phrase honestly be said to close "in a named key".
2. **The walk runs THROUGH the boundaries.** `harmonic_grammar.plan_phrased_progression` carries
   the root that sounded (a pitch class, #0527), the motion class, the direction and the whole
   loop-guard history across every phrase seam. A phrase injects a goal; it never restarts the
   fabric.
3. **The body's LAST phrase keeps its caller's terminal contract** -- `(5,)` for the fortspinnung
   wheel, `()` for the arch's spin, and `()` for the device schedule, whose tail is stated as FIXED
   roots instead (#0527, `composition_model.device_schedule_sounding_roots`): the final prep's V/V
   then V, or the gather's V7 ... I arc, and `(5, 1)` only where neither sounds. Those contracts are
   load-bearing (no V -> IV retrogression into a self-prepared cadence, #0053; no premature tonic
   before the close; hand to a pedal rather than to a cadence) and this module changes none of
   them. It only adds arrivals BEFORE the last one.

Every earlier close is drawn CONDITIONED on the roots stated around it (#0527,
`planner.phrase_close_fit`): the closes already drawn and the fixed roots later passes sound, so a
close breaks no law of the run of stated bars it joins. A phrase that abuts the final prep in the
key whose V -> I that prep's V/V -> V already states (the home dominant) is closed BY it and draws
no close of its own (`closed_by_final_prep`).

The numbers -- which closes, how often, how long a phrase runs, and which of those are measured
and which are authored -- are all in `common.constants_phrase_grammar`, with the measurement that
produced each. Read that file's docstring before arguing with a weight.

Determinism (A005): every draw comes from the injected planner `RngSource`, and only through the
four methods that Protocol declares.
"""

from dataclasses import dataclass
from typing import Mapping

from common.constants_phrase_grammar import (
    PHRASE_CLOSE_BY_FINAL_PREP,
    PHRASE_CLOSE_TERMINAL,
    PHRASE_CLOSES,
    PHRASE_LENGTHS_DIFFER,
    PHRASE_LENGTH_WEIGHTS,
    PHRASE_MIN_BARS,
)
from planner.fixed_roots import FixedRoot
from planner.harmonic_grammar import OPEN_CLOSE, PhraseSpan, plan_phrased_progression
from planner.phrase_close_fit import close_bars, closed_by_fixed, fitting_closes
from planner.key_planner import key_at_bar
from rng import RngSource

# Probability draws are integer tickets out of the weight total, because `RngSource` deliberately
# does not expose `random()`. Mirrors `harmonic_grammar._weighted_pick`; the weights here are raw
# event counts rather than probabilities, so the total is their sum and needs no resolution knob.
# The body's last phrase is named PHRASE_CLOSE_TERMINAL, and a phrase the fixed roots after it close
# (`phrase_close_fit.closed_by_fixed`) PHRASE_CLOSE_BY_FINAL_PREP: it draws no close. Both names live in
# common.constants_phrase_grammar, read by the phrase breath too (L017).


@dataclass(frozen=True)
class Phrase:
    """One phrase: where it starts, how long it runs, the key it closes in, and how.

    `close` is the root-degree pair appended at the phrase's end; `close_name` is the menu row it
    was drawn from (or `terminal` for the body's last phrase, which states its caller's contract
    rather than drawing, or `closed_by_final_prep` for a phrase the final prep closes, #0527).
    Carried so the trace can say what the plan decided -- an arrival the listener is meant to hear
    should be visible in the run's own explanation (D003)."""

    start_bar: int
    bars: int
    key: str
    close_name: str
    close: tuple[int, ...]


def _weighted(*, options: tuple[tuple[object, int], ...], rng: RngSource) -> object:
    """One option drawn in proportion to its integer weight. Deterministic given *rng*."""
    total: int = sum(w for _o, w in options)
    assert total > 0, (
        f"a weighted draw was offered no reachable option: {options}. Every phrase must have at "
        f"least one legal length and one legal close, so an empty support means the menu was "
        f"over-filtered upstream, not that the draw should degrade (L021)."
    )
    ticket: int = rng.randrange(total)
    seen: int = 0
    for option, weight in options:
        seen += weight
        if ticket < seen:
            return option
    return options[-1][0]


def _legal_closes(*, avoid: frozenset[int]) -> tuple[tuple[tuple[str, tuple[int, ...]], int], ...]:
    """The close menu restricted to rows that state no withheld degree.

    A phase that withholds a degree for its whole length (the WTC arch's tonic-withheld spin) can
    still close -- on the dominant -- but it cannot close ON the thing it is withholding, and a
    close that quietly stated it would break the phase's own contract rather than bend it. This
    filters the candidate set rather than reweighting it, exactly as `harmonic_grammar._by_class`
    treats the same constraint one layer down."""
    return tuple(
        ((name, degrees), weight)
        for name, degrees, weight in PHRASE_CLOSES
        if not (set(degrees) & avoid)
    )


def _fit_lengths(*, bars: int, rng: RngSource) -> list[int]:
    """Phrase lengths tiling exactly *bars*, drawn from the authored menu.

    Consecutive draws DIFFER (`PHRASE_LENGTHS_DIFFER`): equal phrases over an invariant cell are a
    loop with extra steps, and "no movement in the slice has all its gaps equal" is the one thing
    the corpus says robustly about spacing (constants_phrase_grammar section 2). The constraint
    binds the DRAW; the final phrase absorbs whatever remains, so a region's last two phrases can
    still match by arithmetic. That is a fitting necessity rather than a drawn repeat, and it is
    the honest place to spend the remainder -- the alternative is a runt phrase that is all close.

    A region too short for one full phrase is one phrase of whatever length it has."""
    if bars < PHRASE_MIN_BARS:
        return [bars]
    lengths: list[int] = []
    remaining: int = bars
    while remaining >= PHRASE_MIN_BARS:
        menu: tuple[tuple[object, int], ...] = tuple(
            (n, w) for n, w in PHRASE_LENGTH_WEIGHTS
            if n <= remaining and not (PHRASE_LENGTHS_DIFFER and lengths and n == lengths[-1])
        )
        if not menu:
            break
        drawn = _weighted(options=menu, rng=rng)
        assert isinstance(drawn, int)
        # Never leave a runt: a remainder below the minimum is absorbed here rather than becoming
        # a phrase that is all punctuation.
        take: int = drawn if remaining - drawn >= PHRASE_MIN_BARS or remaining - drawn == 0 \
            else remaining
        lengths.append(take)
        remaining -= take
    if remaining:
        if not lengths:
            return [bars]
        lengths[-1] += remaining
    return lengths


def _key_regions(
    *, start_bar: int, bars: int, key_journey: list[tuple[int, str]],
) -> list[tuple[int, int, str]]:
    """`(start_bar, bars, key)` runs over [start_bar, start_bar + bars), cut at every key change.

    A phrase must sound in ONE key (rule 1), so the key journey cuts the body before any phrase is
    fitted. Mirrors `fortspinnung_layout._wheel_placements`' key-run split, without its swap cap:
    where a span trades hands is a texture decision and where the harmony arrives is not."""
    assert bars >= 1, f"a phrased body needs >= 1 bar, got {bars}"
    regions: list[tuple[int, int, str]] = []
    seg_start: int = start_bar
    seg_key: str = key_at_bar(key_journey=key_journey, bar=start_bar)
    for bar in range(start_bar + 1, start_bar + bars):
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if key != seg_key:
            regions.append((seg_start, bar - seg_start, seg_key))
            seg_start, seg_key = bar, key
    regions.append((seg_start, start_bar + bars - seg_start, seg_key))
    return regions


def plan_phrases(
    *, start_bar: int, bars: int, key_journey: list[tuple[int, str]], rng: RngSource,
    terminal_close: tuple[int, ...], avoid: frozenset[int] = frozenset(),
    fixed: Mapping[int, FixedRoot] | None = None, max_root_run: int = 2,
) -> tuple[Phrase, ...]:
    """The body's phrases: key regions cut first, lengths fitted inside them, closes drawn.

    The LAST phrase of the whole body takes *terminal_close* verbatim -- its caller's existing
    endpoint contract -- so the handoff to the cadence stamp, the pedal or the wheel's terminal V
    is byte-unchanged by phrasing. Every earlier phrase draws from the measured menu, conditioned on
    the roots stated around it (#0527, `phrase_close_fit`): the closes already drawn and the *fixed*
    roots (absolute bar -> root) later passes will sound. A phrase the fixed roots after it close
    draws none of its own."""
    closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...] = _legal_closes(avoid=avoid)
    assert closes, (
        f"withholding degrees {sorted(avoid)} leaves the close menu empty, so this phase can be "
        f"phrased but never arrive. Widen the phase's contract or leave it unphrased -- a phrase "
        f"without a close is not a phrase."
    )
    fixed = fixed or {}
    stated: dict[int, FixedRoot] = dict(fixed)
    out: list[Phrase] = []
    for region_start, region_bars, key in _key_regions(
        start_bar=start_bar, bars=bars, key_journey=key_journey,
    ):
        bar: int = region_start
        for length in _fit_lengths(bars=region_bars, rng=rng):
            name, degrees = _drawn_close(
                closes=closes, start=bar, bars=length, key=key, stated=stated, fixed=fixed,
                max_root_run=max_root_run, rng=rng, conditioned=bar + length < start_bar + bars)
            out.append(Phrase(start_bar=bar, bars=length, key=key, close_name=name, close=degrees))
            stated.update(close_bars(degrees=degrees, start=bar, bars=length, key=key, fixed=fixed))
            bar += length
    last: Phrase = out[-1]
    out[-1] = Phrase(
        start_bar=last.start_bar, bars=last.bars, key=last.key,
        close_name=PHRASE_CLOSE_TERMINAL, close=terminal_close)
    return tuple(out)


def _drawn_close(
    *, closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...], start: int, bars: int, key: str,
    stated: Mapping[int, FixedRoot], fixed: Mapping[int, FixedRoot], max_root_run: int,
    rng: RngSource, conditioned: bool,
) -> tuple[str, tuple[int, ...]]:
    """One phrase's (close name, close degrees): none where the fixed roots after it close it, else a
    draw from the rows that fit the roots stated around it (every row for the terminal phrase, whose
    drawn close its caller's contract replaces)."""
    if conditioned and closed_by_fixed(start=start, bars=bars, key=key, fixed=fixed):
        return PHRASE_CLOSE_BY_FINAL_PREP, OPEN_CLOSE
    menu = closes if not conditioned else fitting_closes(
        closes=closes, start=start, bars=bars, key=key, stated=stated, fixed=fixed,
        max_root_run=max_root_run)
    drawn = _weighted(options=menu, rng=rng)
    assert isinstance(drawn, tuple)
    return drawn


def plan_phrased_body(
    *, start_bar: int, bars: int, key_journey: list[tuple[int, str]], rng: RngSource,
    terminal_close: tuple[int, ...], opening_degree: int = 1,
    avoid: frozenset[int] = frozenset(), max_root_run: int = 2,
    fixed: Mapping[int, FixedRoot] | None = None,
) -> tuple[tuple[int, ...], tuple[Phrase, ...]]:
    """The whole job in one call: plan the phrases, then walk them.

    Returns `(one root degree per bar, the phrases that produced them)`. Both are wanted at every
    call site -- the degrees go to the spans, the phrases to the trace -- and returning them
    together is what stops a caller from walking a different plan than it reports.

    *max_root_run* is the longest run of one root the walk admits (`harmonic_grammar_sampler._violates_tail`):
    the shared default 2 keeps Bach's first-class prolongation; the device-schedule body passes 1 so
    the harmony moves every bar and the spun surface cannot restate an identical bar (operator
    2026-08-16).

    *fixed* (absolute bar -> root) states the roots later passes will sound on body bars whatever the
    walk draws there -- the device schedule's final prep, seam pivots and gather (#0527) -- so the
    closes are drawn and the bars walked against what is heard."""
    fixed = fixed or {}
    phrases: tuple[Phrase, ...] = plan_phrases(
        start_bar=start_bar, bars=bars, key_journey=key_journey, rng=rng,
        terminal_close=terminal_close, avoid=avoid, fixed=fixed, max_root_run=max_root_run,
    )
    degrees: tuple[int, ...] = plan_phrased_progression(
        phrases=tuple(
            PhraseSpan(bars=p.bars, key=p.key, close=p.close) for p in phrases),
        rng=rng, opening_degree=opening_degree, avoid=avoid, max_root_run=max_root_run,
        fixed={bar - start_bar: root for bar, root in fixed.items()},
    )
    assert len(degrees) == bars, (
        f"the phrase plan produced {len(degrees)} root degrees for {bars} bars. The phrases must "
        f"tile the body exactly -- a mismatch means _fit_lengths left a remainder or a region "
        f"boundary was miscounted, and the device tiling downstream would silently desynchronise."
    )
    return degrees, phrases
