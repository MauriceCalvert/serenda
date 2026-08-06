"""FormalPlan runtime invariants -- a mirror of validation/formal_plan.als.

These are pure predicates over the planned spans: coverage,
non-overlap, stretto-iff-delay, cadence spans, last-cadence-PAC, voice
coverage. They live here (not in formal_planner) so the composition_model
strategies can import them without a cycle: formal_planner imports the
model registry, the registry's strategies import these predicates. The
"declarative registry each model subsets" of genre_pluralism.md S11 is
exactly this -- selection (which subset a model runs) is the strategy's
job; the predicate bodies stay shared code here.

formal_planner re-exports the public names, so external callers and the
figuration_test fixtures keep importing them from formal_planner.
"""

from common.constants_cadence import CADENCE_TYPES
from common.domain import (
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
)
from planner.plan_invariants_checks import (
    assert_coverage,
    assert_voice_coverage,
    build_plan_owners,
)


def validate_cadence_invariants(cadences: list[CadenceSpec]) -> None:
    """Cadence kind/span consistency and a well-formed final close -- the part
    of the formal-plan invariants every composition_model shares. A piece of any
    model must close with a distinctly audible cadence, but NOT necessarily a PAC
    (operator ruling 2026-07-21: "a piece can end with any distinctly audible
    cadence, and decorations around the cadence are permitted"; this relaxes the
    former LastCadenceIsPAC to LastCadenceIsAudible -- any of the CADENCE_TYPES,
    each a genuine cadential arrival, may be the final close). The per-type span
    rules and the must-have-a-final-cadence rule are unchanged."""
    for c in cadences:
        # A PAC spans 2 bars (composta/doppia/finale/piana) OR 3 bars (the grand
        # final cadenza_grande, cadence_notes.md P3 -- template-driven span). IAC
        # and DC have no 3-bar template, so they stay 2.
        if c.cadence_type == "PAC" and c.bars not in (2, 3):
            raise ValueError(
                f"PAC at bar {c.bar} spans {c.bars} bars (expected 2, or 3 for the "
                f"grand final; formal_plan.als PAC_SpanTwoOrThree)"
            )
        if c.cadence_type in ("IAC", "DC") and c.bars != 2:
            raise ValueError(
                f"{c.cadence_type} at bar {c.bar} spans {c.bars} bars "
                f"(formal_plan.als IAC_DC_SpanTwo)"
            )
        # HC and the Phrygian half (#0071) both end open on V in one (or two)
        # bars; neither is a full close.
        if c.cadence_type in ("HC", "PHRYGIAN") and c.bars not in (1, 2):
            raise ValueError(
                f"{c.cadence_type} at bar {c.bar} spans {c.bars} bars "
                f"(formal_plan.als HCSpanOneOrTwo)"
            )
    if not cadences:
        raise ValueError("plan has no cadences (formal_plan.als wf_plan)")
    last: CadenceSpec = max(cadences, key=lambda c: c.bar)
    if last.cadence_type not in CADENCE_TYPES:
        raise ValueError(
            f"last cadence at bar {last.bar} is {last.cadence_type!r}, not a known "
            f"cadence type {sorted(CADENCE_TYPES)} -- the final close must be a "
            f"distinctly audible cadence (formal_plan.als LastCadenceIsAudible; "
            f"operator ruling 2026-07-21 relaxed the former PAC-only requirement, "
            f"but the final must still be a genuine cadence)"
        )


def validate_plan_invariants(
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    voice_count: int,
) -> None:
    """Raise ValueError on any violated formal_plan.als invariant (the
    imitative model's full set: coverage + the entry-coverage family)."""
    # Coverage map: bar -> owning spans.
    owners: dict[int, list[str]] = build_plan_owners(
        entries=entries, episodes=episodes, cadences=cadences, total_bars=total_bars,
    )
    assert_coverage(owners=owners, gap_label="Coverage", overlap_label="Span")

    # Stretto iff delay.
    for e in entries:
        if (e.treatment == "stretto") != (e.delay is not None):
            raise ValueError(
                f"Entry at bar {e.bar}: treatment {e.treatment!r} with "
                f"delay {e.delay!r} (formal_plan.als StrettoIffDelay)"
            )

    validate_cadence_invariants(cadences=cadences)

    # Voice coverage and index validity.
    assert_voice_coverage(entries=entries, episodes=episodes, voice_count=voice_count)


def validate_figuration_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> None:
    """The figuration model's invariant set (prelude_probe.md S4.2):
    coverage / non-overlap / last-cadence-PAC. The entry-coverage family
    (every voice leads an entry, entries >= voice_count, stretto-iff-delay)
    is dropped -- it is false for a prelude by design."""
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for fg in figurations:
        assert fg.bars >= 1, f"figuration span at bar {fg.start_bar} has no bars"
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            assert 1 <= b <= total_bars, f"figuration bar {b} out of bounds"
            owners[b].append(f"Figuration@{fg.start_bar}")
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")

    assert_coverage(
        owners=owners,
        gap_label="Figuration coverage",
        overlap_label="Figuration span",
    )

    validate_cadence_invariants(cadences=cadences)


def validate_periodic_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    home_key: str,
    dominant_key: str,
) -> None:
    """The periodic (dance) model's invariant set (genre_pluralism.md S4):
    the figuration coverage set PLUS the binary-form contract -- two
    symmetric halves divided by a structural MEDIAL cadence that tonicises
    the dominant (I->V), and a final PAC back in the tonic (V->I). This is
    what makes a dance a dance rather than a through-composed prelude, so
    it is the invariant the figuration set lacks."""
    validate_figuration_invariants(
        figurations=figurations, cadences=cadences, total_bars=total_bars,
    )
    by_bar: list[CadenceSpec] = sorted(cadences, key=lambda c: c.bar)
    if len(by_bar) < 2:
        raise ValueError(
            "periodic binary form needs a medial and a final cadence "
            f"(got {len(by_bar)})"
        )
    medial: CadenceSpec = by_bar[-2]
    final: CadenceSpec = by_bar[-1]
    if final.local_key != home_key:
        raise ValueError(
            f"periodic final cadence must close in the tonic {home_key!r}, "
            f"got {final.local_key!r}"
        )
    if medial.local_key != dominant_key:
        raise ValueError(
            f"periodic medial cadence must tonicise the dominant "
            f"{dominant_key!r} (the I->V half-close), got {medial.local_key!r}"
        )
    midpoint: int = total_bars // 2
    if abs(medial.bar - midpoint) > 1:
        raise ValueError(
            f"periodic medial cadence at bar {medial.bar} is not at the "
            f"binary midpoint {midpoint}: the two halves are not symmetric"
        )


def validate_periodic_continuous_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    home_key: str,
    key_journey: list[tuple[int, str]],
) -> None:
    """The CONTINUOUS, modulating periodic (dance) invariant set -- the
    circle-of-fifths minuet (operator 2026-07-08; constants_form
    PERIODIC_CIRCLE_OF_FIFTHS). The figuration coverage set PLUS the continuous
    contract: exactly ONE structural cadence (the final PAC, closing home in the
    tonic) and a key journey that actually MODULATES and returns home. This is the
    operator's no-interior-cadences flow (2026-07-06) applied to the dance -- the
    tune spins continuously DOWN the circle of fifths and cadences only home, so
    there is no medial dominant close. It is therefore precisely the plan the
    binary set (validate_periodic_invariants) rejects, and vice versa: this set
    rejects a binary two-cadence plan, an off-home close, and a journey that never
    leaves the tonic."""
    validate_figuration_invariants(
        figurations=figurations, cadences=cadences, total_bars=total_bars,
    )
    # Continuous form: one structural cadence only (the final PAC; validate_
    # cadence_invariants above already proved the last cadence is a PAC).
    if len(cadences) != 1:
        raise ValueError(
            f"a continuous (modulating) periodic form takes exactly one "
            f"structural cadence, the final PAC; got {len(cadences)}"
        )
    final: CadenceSpec = cadences[0]
    if final.local_key != home_key:
        raise ValueError(
            f"the continuous periodic form must close home in the tonic "
            f"{home_key!r}, got {final.local_key!r}"
        )
    # It must genuinely travel: open on home, return to home for the close, and
    # visit at least one other key between (else it is not a modulation).
    assert key_journey, "empty key journey"
    if key_journey[0][1] != home_key:
        raise ValueError(
            f"the key journey must open on the home key {home_key!r}, got "
            f"{key_journey[0][1]!r}"
        )
    if key_journey[-1][1] != home_key:
        raise ValueError(
            f"the key journey must return to the home key {home_key!r} for the "
            f"final cadence, got {key_journey[-1][1]!r}"
        )
    visited: set[str] = {k for _, k in key_journey}
    if len(visited) < 2:
        raise ValueError(
            f"a modulating periodic form must visit more than the home key; the "
            f"journey stays in {sorted(visited)}"
        )


def validate_variation_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    ground_len: int,
) -> None:
    """The variation/ground (chaconne) model's invariant set
    (genre_pluralism.md S4/S9): the figuration coverage set PLUS the
    ground-recurrence contract -- the body is a tiling of whole ground cycles
    from bar 1, and the form is CONTINUOUS (exactly one structural cadence,
    the final PAC; a chaconne is not spanned). The two clauses are what
    make this a ground and not a through-composed prelude, so they are the
    invariants the figuration set lacks.

    Ground recurrence: every span states the WHOLE ground (`ground_len`
    bars) except the last, which yields its tail to the final cadence and so
    may be shorter (a proper prefix). A span longer than the ground, or an
    interior span shorter than it, means the substrate does not recur intact
    -- the defining property of the model."""
    validate_figuration_invariants(
        figurations=figurations, cadences=cadences, total_bars=total_bars,
    )
    if len(cadences) != 1:
        raise ValueError(
            f"variation/ground form is continuous: it takes exactly one "
            f"structural cadence (the final PAC), got {len(cadences)}"
        )
    by_bar: list[FigurationSpec] = sorted(figurations, key=lambda f: f.start_bar)
    if not by_bar:
        raise ValueError("variation/ground form has no ground cycles")
    for fg in by_bar[:-1]:
        if fg.bars != ground_len:
            raise ValueError(
                f"variation ground cycle at bar {fg.start_bar} spans "
                f"{fg.bars} bars, not the ground length {ground_len}: an "
                f"interior cycle must state the whole ground (it recurs intact)"
            )
    last: FigurationSpec = by_bar[-1]
    if last.bars > ground_len:
        raise ValueError(
            f"variation final ground cycle at bar {last.start_bar} spans "
            f"{last.bars} bars, longer than the ground length {ground_len}"
        )


def assert_declared_total_matches_spans(*, plan: FormalPlan, close_bars: range) -> None:
    """The body's spans reach exactly the length its model declared, and the piece's
    total is that body plus the close the engine actually appended (S4.7).

    Called ONLY from the post-close gate (S5.10 step 5). At plan time `total_bars` and
    `body_bars` are equal and `close_bars` is empty, so running it there would prove
    nothing; after the close engine has extended `total_bars` and left `body_bars` alone,
    the two are genuinely different numbers and the comparison bites.

    `len(close_bars)`, never `ClosePlan.span_bars` -- reading the length off the range the
    engine actually returned is what stops the check agreeing with a draw the engine did
    not honour. There is no `close` in scope at this gate in any case.

    Assertion 1 closes the silent failure at `output/rest_fill.py:81`, which fills bars
    1..`total_bars` with rests: a total that overshoots the produced music engraves as
    silence rather than failing.
    """
    reach: list[int] = (
        [f.start_bar + f.bars - 1 for f in plan.figurations]
        + [e.start_bar + e.bars - 1 for e in plan.episodes]
        + [c.bar for c in plan.cadences if c.bar <= plan.body_bars]
    )
    body_reach: int = max(reach) if reach else 0
    if body_reach != plan.body_bars:
        raise ValueError(
            f"the body's spans reach bar {body_reach} but the model declared "
            f"{plan.body_bars} bars; an undershoot engraves as silence (rest_fill), an "
            f"overshoot means a span runs past the length its own model derived"
        )
    if plan.total_bars != plan.body_bars + len(close_bars):
        raise ValueError(
            f"the plan declares {plan.total_bars} total bars but its body is "
            f"{plan.body_bars} and the close engine appended {len(close_bars)}; the "
            f"piece's length must be stated in exactly one place"
        )
