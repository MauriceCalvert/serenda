"""FormalPlan runtime invariants -- the authority (the Alloy model they once mirrored,
validation/formal_plan.als, was never executed and was archived 2026-09-15).

These are pure predicates over the planned spans: coverage,
non-overlap, stretto-iff-delay, cadence spans, last-cadence-PAC, voice
coverage. They live here (not in formal_planner) so the composition_model
strategies can import them without a cycle: formal_planner imports the
model registry, the registry's strategies import these predicates. The
"declarative registry each model subsets" of genre_pluralism.md S11 (design
doc retired at 6d27e2b8) is exactly this -- selection (which subset a model
runs) is the strategy's
job; the predicate bodies stay shared code here.

formal_planner re-exports the public names, so external callers and the
figuration_test fixtures keep importing them from formal_planner.
"""

from common.constants_cadence import (
    CADENCE_INTERIOR_WEIGHTS,
    CADENCE_SLOT_FINAL,
    CADENCE_TYPES,
    CADENCE_WEIGHT_BARS,
)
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
from planner.plan_invariants_device import validate_device_specs


def validate_cadence_invariants(cadences: list[CadenceSpec]) -> None:
    """Cadence weight/span consistency and a well-formed final close -- the part
    of the formal-plan invariants every composition_model shares.

    Two rules the cadence redesign adds (cadence_redesign.md sec 6.3 / 7.8):

    * D017 -- interior lightness: an interior cadence (any non-final slot) may draw
      only a COMMA/LIGHT gesture. A full/grand interior stop is a plan defect (the
      falsifiable half of D017); this is what removes the "1.5-bar anvil" mid-flow.
    * Span follows WEIGHT: a comma/light interior is one bar, a full close two, the
      grand three (HC/PHRYGIAN end open in one or two bars either way). A specless
      fixture (no weight) falls back to the legacy per-type span rule.

    The final close must still be a distinctly audible cadence, but NOT necessarily a
    PAC (operator ruling 2026-07-21: LastCadenceIsPAC -> LastCadenceIsAudible -- any
    CADENCE_TYPES member, a genuine arrival, may close a piece; the imperfect/tenth
    IAC final and the attacca half/Phrygian final are now reachable)."""
    for c in cadences:
        # D017: the interior-weight cap (cadence_redesign.md sec 6.3, 7.8).
        if c.slot is not None and c.slot != CADENCE_SLOT_FINAL and c.weight is not None:
            if c.weight not in CADENCE_INTERIOR_WEIGHTS:
                raise ValueError(
                    f"interior cadence at bar {c.bar} (slot {c.slot!r}) carries weight "
                    f"{c.weight!r}, but D017 caps every interior at "
                    f"{sorted(CADENCE_INTERIOR_WEIGHTS)} -- no interior may be a full/grand "
                    f"stop (cadence_redesign.md sec 6.3)"
                )
        # HC/PHRYGIAN end open on the dominant in one (or two) bars, any weight.
        if c.cadence_type in ("HC", "PHRYGIAN"):
            if c.bars not in (1, 2):
                raise ValueError(
                    f"{c.cadence_type} at bar {c.bar} spans {c.bars} bars "
                    f"(invariantHCSpanOneOrTwo)"
                )
        elif c.weight is not None:
            expected: int = CADENCE_WEIGHT_BARS[c.weight]
            if c.bars != expected:
                raise ValueError(
                    f"{c.cadence_type} at bar {c.bar} weight {c.weight!r} spans {c.bars} "
                    f"bars, expected {expected} (weight-driven span, cadence_redesign.md sec 6.1)"
                )
        else:
            # Legacy per-type span (weightless fixtures): PAC 2 or 3, IAC/DC 2.
            if c.cadence_type == "PAC" and c.bars not in (2, 3):
                raise ValueError(
                    f"PAC at bar {c.bar} spans {c.bars} bars (expected 2, or 3 for the "
                    f"grand final; invariant PAC_SpanTwoOrThree)"
                )
            if c.cadence_type in ("IAC", "DC") and c.bars != 2:
                raise ValueError(
                    f"{c.cadence_type} at bar {c.bar} spans {c.bars} bars "
                    f"(invariantIAC_DC_SpanTwo)"
                )
    if not cadences:
        raise ValueError("plan has no cadences (invariantwf_plan)")
    last: CadenceSpec = max(cadences, key=lambda c: c.bar)
    if last.cadence_type not in CADENCE_TYPES:
        raise ValueError(
            f"last cadence at bar {last.bar} is {last.cadence_type!r}, not a known "
            f"cadence type {sorted(CADENCE_TYPES)} -- the final close must be a "
            f"distinctly audible cadence (invariantLastCadenceIsAudible; "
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
    """Raise ValueError on any violated plan invariant (the
    imitative model's full set: coverage + the entry-coverage family)."""
    # Coverage map: bar -> owning spans.
    owners: dict[int, list[str]] = build_plan_owners(
        entries=entries, episodes=episodes, cadences=cadences, total_bars=total_bars,
    )
    assert_coverage(owners=owners, gap_label="Coverage", overlap_label="Span")

    # The duetto device spec-invariants (StrettoIffDelay widened + MirrorStrettoIffOffset +
    # ExchangeIffShift, bicinium_genre.md S3.4); vacuously true on every non-duetto plan.
    validate_device_specs(entries=entries, episodes=episodes)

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
    """The periodic (dance) model's invariant set (genre_pluralism.md S4,
    design doc retired at 6d27e2b8):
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


def validate_variation_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    ground_len: int,
) -> None:
    """The variation/ground (chaconne) model's invariant set
    (genre_pluralism.md S4/S9, design doc retired at 6d27e2b8): the figuration
    coverage set PLUS the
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

    Called from the post-close gate at the end of `formal_planner.plan` (S5.10 step 5 as built:
    the close engine appends at plan time, unified_close.md Stage 3), where `total_bars` (the
    piece) and `body_bars` (the declared body) are genuinely different numbers and the comparison
    bites. The reach counts every body span kind -- figurations, episodes, imitative ENTRIES and
    the cadences inside the body -- so it holds for every genre.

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
        + [e.bar + e.entry_bars - 1 for e in plan.entries]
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
