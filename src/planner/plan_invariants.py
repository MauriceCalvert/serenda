"""FormalPlan runtime invariants -- a mirror of validation/formal_plan.als.

These are pure predicates over the planned sections: coverage,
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

from common.domain import CadenceSpec, EntrySpec, EpisodeSpec, FigurationSpec


def _entry_range(e: EntrySpec) -> range:
    return range(e.bar, e.bar + e.entry_bars)


def _episode_range(ep: EpisodeSpec) -> range:
    return range(ep.start_bar, ep.start_bar + ep.bars)


def _cadence_range(c: CadenceSpec) -> range:
    return range(c.bar - c.bars + 1, c.bar + 1)


def validate_cadence_invariants(cadences: list[CadenceSpec]) -> None:
    """Cadence kind/span consistency and last-cadence-PAC -- the part of
    the formal-plan invariants every composition_model shares (a piece
    of any model must close with a final PAC)."""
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
    if last.cadence_type != "PAC":
        raise ValueError(
            f"last cadence at bar {last.bar} is {last.cadence_type}, not PAC "
            f"(formal_plan.als LastCadenceIsPAC)"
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
    # Coverage map: bar -> owning sections.
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for e in entries:
        for b in _entry_range(e):
            assert 1 <= b <= total_bars, f"entry bar {b} out of bounds"
            owners[b].append(f"Entry@{e.bar}")
    for ep in episodes:
        for b in _episode_range(ep):
            assert 1 <= b <= total_bars, f"episode bar {b} out of bounds"
            owners[b].append(f"Episode@{ep.start_bar}")
    for c in cadences:
        for b in _cadence_range(c):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")

    gaps: list[int] = [b for b, o in owners.items() if len(o) == 0]
    if gaps:
        raise ValueError(f"Coverage gaps at bars {gaps} (formal_plan.als NoGaps)")
    overlaps: list[str] = [
        f"bar {b}: {' + '.join(o)}" for b, o in owners.items() if len(o) > 1
    ]
    if overlaps:
        raise ValueError(
            "Section overlaps (formal_plan.als no_cross_overlap): "
            + "; ".join(overlaps)
        )

    # Stretto iff delay.
    for e in entries:
        if (e.treatment == "stretto") != (e.delay is not None):
            raise ValueError(
                f"Entry at bar {e.bar}: treatment {e.treatment!r} with "
                f"delay {e.delay!r} (formal_plan.als StrettoIffDelay)"
            )

    validate_cadence_invariants(cadences=cadences)

    # Voice coverage and index validity.
    leads: set[int] = {e.lead_voice for e in entries}
    for v in range(voice_count):
        if v not in leads:
            raise ValueError(
                f"voice {v} never leads an entry (formal_plan.als AllVoicesCovered)"
            )
    for e in entries:
        if not 0 <= e.lead_voice < voice_count:
            raise ValueError(f"entry lead_voice {e.lead_voice} out of range")
    for ep in episodes:
        if not 0 <= ep.lead_voice < voice_count:
            raise ValueError(f"episode lead_voice {ep.lead_voice} out of range")
    if len(entries) < voice_count:
        raise ValueError(
            f"{len(entries)} entries < {voice_count} voices "
            f"(formal_plan.als EntryCountAtLeastVoices)"
        )


def validate_figuration_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    episodes: tuple[EpisodeSpec, ...] = (),
) -> None:
    """The figuration model's invariant set (prelude_probe.md S4.2):
    coverage / non-overlap / last-cadence-PAC. The entry-coverage family
    (every voice leads an entry, entries >= voice_count, stretto-iff-delay)
    is dropped -- it is false for a prelude by design.

    *episodes* is the Fortspinnung-treatment seam (component_refactor_plan.md
    Part B, I1): a periodic/figuration model may develop its material by
    carving a body span into a spun-out development episode, which then owns
    those bars. Episodes participate in the SAME coverage/non-overlap check as
    figurations, so a carved bar left uncovered is a gap and a bar claimed by
    both a figuration and an episode is an overlap -- both raise. It defaults
    empty, so the through-composed prelude and the variation ground (which pass
    no episodes) are byte-identical."""
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for fg in figurations:
        assert fg.bars >= 1, f"figuration span at bar {fg.start_bar} has no bars"
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            assert 1 <= b <= total_bars, f"figuration bar {b} out of bounds"
            owners[b].append(f"Figuration@{fg.start_bar}")
    for ep in episodes:
        assert ep.bars >= 1, f"episode span at bar {ep.start_bar} has no bars"
        for b in _episode_range(ep):
            assert 1 <= b <= total_bars, f"episode bar {b} out of bounds"
            owners[b].append(f"Episode@{ep.start_bar}")
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")

    gaps: list[int] = [b for b, o in owners.items() if len(o) == 0]
    if gaps:
        raise ValueError(
            f"Figuration coverage gaps at bars {gaps} (formal_plan.als NoGaps)"
        )
    overlaps: list[str] = [
        f"bar {b}: {' + '.join(o)}" for b, o in owners.items() if len(o) > 1
    ]
    if overlaps:
        raise ValueError(
            "Figuration section overlaps (formal_plan.als no_cross_overlap): "
            + "; ".join(overlaps)
        )

    validate_cadence_invariants(cadences=cadences)


def validate_periodic_invariants(
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
    home_key: str,
    dominant_key: str,
    episodes: tuple[EpisodeSpec, ...] = (),
) -> None:
    """The periodic (dance) model's invariant set (genre_pluralism.md S4):
    the figuration coverage set PLUS the binary-form contract -- two
    symmetric halves divided by a structural MEDIAL cadence that tonicises
    the dominant (I->V), and a final PAC back in the tonic (V->I). This is
    what makes a dance a dance rather than a through-composed prelude, so
    it is the invariant the figuration set lacks.

    *episodes* carries the Fortspinnung development treatment (I1): a
    development span replaces a body figuration, so figurations + episodes +
    cadences must jointly tile the piece. Default empty keeps the pre-I1
    (figuration-only) periodic plan byte-identical."""
    validate_figuration_invariants(
        figurations=figurations, cadences=cadences, total_bars=total_bars,
        episodes=episodes,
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
    (genre_pluralism.md S4/S9): the figuration coverage set PLUS the
    ground-recurrence contract -- the body is a tiling of whole ground cycles
    from bar 1, and the form is CONTINUOUS (exactly one structural cadence,
    the final PAC; a chaconne is not sectioned). The two clauses are what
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
