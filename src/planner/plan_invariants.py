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

formal_planner re-exports the public names, so external callers (formal_planner_test)
keep importing them from formal_planner, their historical home.
"""

from common.constants_cadence import (
    CADENCE_INTERIOR_WEIGHTS,
    CADENCE_SLOT_FINAL,
    CADENCE_TYPES,
    CADENCE_WEIGHT_BARS,
)
from common.domain import (
    CadenceSpec,
    DevelopmentPlan,
    EntrySpec,
    EpisodeSpec,
    ExhibitionLedger,
    FigurationSpec,
    FormalPlan,
)
from planner.plan_invariants_checks import (
    assert_coverage,
    build_plan_owners,
)
from planner.plan_invariants_development import validate_development
from planner.plan_invariants_device import validate_device_specs
from planner.plan_invariants_exhibition import validate_exhibition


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
    key_journey: list[tuple[int, str]] | None = None,
    development: DevelopmentPlan | None = None,
    ledger: ExhibitionLedger | None = None,
) -> None:
    """Raise ValueError on any violated plan invariant (the
    imitative model's full set: coverage + the entry-coverage family).

    `key_journey` + `development` add W1's caused-development set and `ledger` W2's exhibition
    set; all three default to None so a plan built without them (a test DTO) keeps the historical
    checks alone."""
    # Coverage map: bar -> owning spans.
    owners: dict[int, list[str]] = build_plan_owners(
        entries=entries, episodes=episodes, cadences=cadences, total_bars=total_bars,
    )
    assert_coverage(owners=owners, gap_label="Coverage", overlap_label="Span")

    # The duetto device spec-invariants (StrettoIffDelay widened + MirrorStrettoIffOffset +
    # ExchangeIffShift, duetto_genre.md S3.4); vacuously true on every non-duetto plan.
    validate_device_specs(entries=entries, episodes=episodes)

    # The caused development (W1) and the exhibition (W2). Both vacuous without their plan.
    if development is not None and key_journey is not None:
        validate_development(
            entries=entries, episodes=episodes, cadences=cadences,
            key_journey=key_journey, development=development)
    validate_exhibition(entries=entries, episodes=episodes, ledger=ledger)

    validate_cadence_invariants(cadences=cadences)

    # Voice coverage and lead-index validity moved into the owner-turn emitter's post-condition (T1a,
    # `planner.entry_rotation_turns`, nvoice_parts.md S10.6 item 118), which the imitative model calls next.


def validate_figuration_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> None:
    """The figuration-span invariant set, run by the device_schedule and
    prelude_arch models and, inside validate_periodic_invariants, the periodic
    model: coverage / non-overlap / last-cadence-PAC. First specified for the
    excised figuration Form (prelude_probe.md S4.2, design doc retired at
    6d27e2b8). The entry-coverage family (every voice leads an entry,
    entries >= voice_count, stretto-iff-delay) is dropped -- it is false for a
    span-tiled body by design."""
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
    medial_key: str,
    medial_bars: tuple[int, int],
) -> None:
    """The periodic model's invariant set (genre_pluralism.md S4,
    design doc retired at 6d27e2b8):
    the figuration coverage set PLUS the binary-form contract -- two
    halves divided by a structural MEDIAL cadence in the planned medial key
    at the planned bar, and a final PAC back in the tonic. A dance's medial
    tonicises the dominant within a bar of the midpoint; a measured binary
    plan (planner.binary_plan) names its own key -- V, v, bIII, or home for
    a half close -- and its own double bar (*medial_bars*, inclusive). The medial
    is the LAST close at or before the double bar: a measured plan's phrase
    closes (planner.phrase_plan) precede it in the first half and follow it in
    the second, so it is found by bar, never by position from the end."""
    validate_figuration_invariants(
        figurations=figurations, cadences=cadences, total_bars=total_bars,
    )
    by_bar: list[CadenceSpec] = sorted(cadences, key=lambda c: c.bar)
    if len(by_bar) < 2:
        raise ValueError(
            "periodic binary form needs a medial and a final cadence "
            f"(got {len(by_bar)})"
        )
    final: CadenceSpec = by_bar[-1]
    before: list[CadenceSpec] = [c for c in by_bar[:-1] if c.bar <= medial_bars[1]]
    if not before:
        raise ValueError(
            f"periodic binary form has no medial cadence at or before its planned "
            f"double bar {medial_bars}: the halves are not the plan's"
        )
    medial: CadenceSpec = before[-1]
    if final.local_key != home_key:
        raise ValueError(
            f"periodic final cadence must close in the tonic {home_key!r}, "
            f"got {final.local_key!r}"
        )
    if medial.local_key != medial_key:
        raise ValueError(
            f"periodic medial cadence must sound in the planned medial key "
            f"{medial_key!r}, got {medial.local_key!r}"
        )
    if not medial_bars[0] <= medial.bar <= medial_bars[1]:
        raise ValueError(
            f"periodic medial cadence at bar {medial.bar} is not at the "
            f"planned double bar {medial_bars}: the halves are not the plan's"
        )


def assert_declared_total_matches_spans(*, plan: FormalPlan, close_bars: range) -> None:
    """The body's spans reach exactly the length its model declared, and the piece's
    total is that body plus the close the engine actually appended (S4.7).

    Called from the post-close gate at the end of `formal_planner.plan` (S5.10 step 5 as built:
    the close engine appends at plan time, unified_close.md Stage 3), where `total_bars` (the
    piece) and `body_bars` (the declared body) are genuinely different numbers and the comparison
    bites. The reach counts every body span kind -- figurations, episodes, imitative ENTRIES and
    the cadences inside the body -- so it holds for every genre.

    `len(close_bars)`, never a drawn close budget -- reading the length off the range the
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
