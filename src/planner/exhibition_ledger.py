"""BUILD the exhibition ledger: this pair's certified combinations, in build order, by station.

The duetto's dramaturgy is the ordered exhibition of a grail subject's certified capabilities
(duetto_genre.md S2.1-S2.2, operator ruling 2026-08-23: the FULL set, each offset), kept to
"each technique about once" by the 2026-08-24 length ruling. Both hold here: the combinations are
enumerated once per piece and each is placed exactly once.

Build order (duetto S2.2 rows 2-8, compressed to the ruled compact scope):
    exchanges (panels) -> inversion (first arrival) -> mirror strettos, then the further self
    strettos (the far-point pile) -> the best self stretto (the peroration).
The BEST self offset is reserved for the peroration because that entry is the piece's last word;
every further certified offset stacks in the pile behind the mirror strettos (row 7's super-climax:
a pair whose self- and mirror-offsets coincide has them abutting) -- up to Bach's own pile size.
Past it they TRAVEL (operator ruling 2026-09-28, cap and spread): a pile of seven same-key
statements was heard circling in one key (blind Bob, duetto D/37), so the pile keeps its first
`pile_entries_max - 1` combinations in build order and the rest are exhibited once each on
development entries in other keys (`DevelopmentPlan.travel_bars`).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import NO_STRETTO
from common.domain import (
    TRAVEL_STATION,
    Combination,
    DeviceSchedule,
    EntrySpec,
    EpisodeSpec,
    ExhibitionLedger,
    GeneratedSubjectPair,
    ResolvedBrief,
)
from counterpoint.inversion_counter import inversion_counter
from counterpoint.stretto_tail import entry_overhang
from planner.development_links import pile_sizes_interior
from planner.entry_planner_mirror import certified_inversion_stretto_delays
from planner.entry_planner_treatment import certified_stretto_delays, stretto_viable
from theory.metre import beat_length


def build_ledger(
    *, pair: GeneratedSubjectPair, schedule: DeviceSchedule | None, stretto: str,
    pile_entries_max: int,
) -> ExhibitionLedger:
    """This pair's certified combinations in build order, none placed yet.

    `schedule=None` reads as `DeviceSchedule()` -- the byte-neutral defaults -- so the
    off-schedule genres and the test fixtures take one code path. A pair certifying nothing yields
    an EMPTY ledger: every entry is then a statement, which stays lawful for any genre whose rung
    guarantees nothing, while the duetto's `grail` rung guarantees a non-empty one. The invention's
    line frame certifies every row at the octave, so since the 2026-09-22 ruling gave it
    `deploy_exchange: [8]` (#0496 axis 1) its ledger holds an exchange on every seed.

    *pile_entries_max* caps the far-point pile at Bach's size, its arrival included; it has no
    default, since a silent "uncapped" would disable the cap (L031)."""
    plan: DeviceSchedule = schedule if schedule is not None else DeviceSchedule()
    combinations: list[Combination] = []
    _add_exchanges(out=combinations, pair=pair, plan=plan)
    _add_inversion(out=combinations, pair=pair)
    _add_mirror_strettos(out=combinations, pair=pair, plan=plan)
    _add_self_strettos(out=combinations, pair=pair, stretto=stretto)
    return ExhibitionLedger(combinations=_capped(
        combinations=combinations, pile_entries_max=pile_entries_max))


def ledger_for(*, brief: ResolvedBrief, pair: GeneratedSubjectPair) -> ExhibitionLedger:
    """This piece's ledger before anything is placed: the pair's certified combinations under the
    brief's device schedule and stretto knob. ONE statement of it, read by the journey's
    reservation (`composition_model.imitative_reservation`, which sizes the far point's area for
    the pile the ledger owes) and by `ImitativeModel.build_spans` (which places it), so the length
    the body is floored at and the plan it then carries read the same ledger. The pile's cap is the
    largest INTERIOR pile of the genre's device slice (`pile_sizes_interior`)."""
    assert brief.device_grammar, (
        f"{brief.genre} builds an exhibition ledger but names no device_grammar slice, so the "
        f"far-point pile has no corpus size to be capped at: set device_grammar in its genre file")
    return build_ledger(
        pair=pair, schedule=DeviceSchedule.from_brief(brief), stretto=brief.stretto,
        pile_entries_max=max(pile_sizes_interior(slice_name=brief.device_grammar)))


def _capped(
    *, combinations: list[Combination], pile_entries_max: int,
) -> tuple[Combination, ...]:
    """The combinations with every far-point one past the pile's first `pile_entries_max - 1` --
    `pile_floor` counts the arrival that opens the pile -- moved to the TRAVEL station, in build
    order. Ordinals are untouched, so `next_for` still hands each station out in build order."""
    assert pile_entries_max >= 2, (
        f"a pile cap of {pile_entries_max} entries: a pile is its arrival and at least one "
        f"stretto, so the corpus maximum it is read from cannot be under 2")
    piled: list[Combination] = [c for c in combinations if c.station == "far_point_pile"]
    travelling: frozenset[int] = frozenset(c.ordinal for c in piled[pile_entries_max - 1:])
    return tuple(
        replace(c, station=TRAVEL_STATION) if c.ordinal in travelling else c
        for c in combinations)


def _append(out: list[Combination], *, kind: str, station: str,
            offset: Fraction | None = None, interval: int | None = None) -> None:
    out.append(Combination(kind=kind, offset=offset, interval=interval,
                           station=station, ordinal=len(out)))


def _add_exchanges(
    *, out: list[Combination], pair: GeneratedSubjectPair, plan: DeviceSchedule,
) -> None:
    """Every scheduled double-counterpoint interval the pair actually certifies, in the
    schedule's own build order (8, 10, 12 = octave, tenth, twelfth). A genre with no schedule
    deploys none."""
    for interval in plan.deploy_exchange:
        if interval in pair.invertible_at:
            _append(out, kind="exchange", station="panel", interval=interval)


def _add_inversion(*, out: list[Combination], pair: GeneratedSubjectPair) -> None:
    """The inversion panel, mid-journey. An interior inversion ON an arrival is legal -- it carries
    an independent counter-line constructed against the inverted subject (#0368), so it can plant
    the arrival's chord root where a stretto cannot (ruling 2026-08-07)."""
    if inversion_counter(pair) is not None:
        _append(out, kind="inversion", station="first_arrival")


def _add_mirror_strettos(
    *, out: list[Combination], pair: GeneratedSubjectPair, plan: DeviceSchedule,
) -> None:
    """Every certified mirror-stretto offset, best first -- the subject against its own melodic
    inversion, the fourth grail capability. Only under the schedule that deploys it."""
    if not plan.deploy_mirror_stretto:
        return
    for offset in certified_inversion_stretto_delays(pair):
        _append(out, kind="mirror_stretto", station="far_point_pile", offset=offset)


def _add_self_strettos(
    *, out: list[Combination], pair: GeneratedSubjectPair, stretto: str,
) -> None:
    """The best certified self offset that lands on a beat to the peroration (`_peroration_offset`), every
    other one to the pile in rank order.

    `certified_stretto_delays` ranks by (quality, overlap), which is identical to duetto S2.2
    row 8's "tightest" on every committed row today; they part only where a wider offset has the
    higher quality, and then quality wins -- the sweep certified the sound, not the distance. A
    legacy scalar `stretto_offset` with no list yields exactly one combination carrying that
    scalar (reachable only from test fixtures: no live pair source sets it)."""
    if stretto == NO_STRETTO or not stretto_viable(pair):
        return
    offsets: list[Fraction] = certified_stretto_delays(pair)
    if not offsets:
        assert pair.stretto_offset is not None, "stretto_viable without an offset or a list"
        offsets = [pair.stretto_offset]
    final: Fraction = _peroration_offset(pair=pair, offsets=offsets)
    for offset in offsets:
        if offset != final:
            _append(out, kind="stretto", station="far_point_pile", offset=offset)
    _append(out, kind="stretto", station="peroration", offset=final)


def _peroration_offset(*, pair: GeneratedSubjectPair, offsets: list[Fraction]) -> Fraction:
    """The peroration's offset: the best-ranked certified one whose overhang (`stretto_tail.entry_overhang`, the
    builder's own statement) lands on a beat, so the dominant preparation after the last stretto opens on its
    ending and nothing waits for the beat (operator ruling 2026-10-02, duetto D/37 bar 44: a 5/16 overhang held one
    note alone for most of a beat). The best of all where none lands on a beat."""
    bar: Fraction = Fraction(pair.metre[0], pair.metre[1])
    beat: Fraction = beat_length(metre=pair.metre)
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    entry_bars: int = -(-span // bar)
    return next((o for o in offsets
                 if entry_overhang(pair, o, entry_bars, bar) % beat == 0), offsets[0])


def mark_exchanges(
    *, ledger: ExhibitionLedger, episodes: list[EpisodeSpec],
) -> ExhibitionLedger:
    """Mark every exchange the planned episodes actually exhibit.

    The episode planner reads `exchange_for_panel` to stamp `EpisodeSpec.exchange_interval`; this
    closes the loop from what was PLANNED back onto the ledger, so `LedgerPlaced` can refuse a
    plan that left a certified exchange unexhibited rather than discovering it in the notes."""
    owed: dict[int, int] = {}
    for combo in ledger.exchanges():
        assert combo.interval is not None, "an exchange combination with no interval"
        owed.setdefault(combo.interval, combo.ordinal)
    out: ExhibitionLedger = ledger
    for episode in episodes:
        if episode.exchange_interval is None:
            continue
        ordinal: int | None = owed.get(episode.exchange_interval)
        assert ordinal is not None, (
            f"the episode at bar {episode.start_bar} exhibits a voice exchange at the "
            f"{episode.exchange_interval}th, which this pair's exhibition never certified: the "
            f"interval must come from the ledger (exchange_for_panel), never from a cycle")
        out = out.mark(ordinal=ordinal)
    return out


def exhibition_line(
    *, ledger: ExhibitionLedger, entries: list[EntrySpec], episodes: list[EpisodeSpec],
) -> str:
    """The `L1 Exhibition` trace line: what was PLACED, in bar order.

    Chaz reads it against the pair's certification (every certified combination once) and against
    the `L2 Cause` lines (every device on its station)."""
    placed: list[tuple[int, str]] = [
        (e.bar, f"{ledger.combinations[e.combination].kind}"
                f"@{ledger.combinations[e.combination].offset} bar {e.bar}"
                f"{' travel' if ledger.combinations[e.combination].station == TRAVEL_STATION else ''}")
        for e in entries if e.combination is not None
    ] + [
        (ep.start_bar, f"exchange@{ep.exchange_interval} "
                       f"bars {ep.start_bar}-{ep.start_bar + ep.bars - 1}")
        for ep in episodes if ep.exchange_interval is not None
    ]
    owed: str = "" if not ledger.unplaced() else (
        " UNPLACED=" + ",".join(c.kind for c in ledger.unplaced()))
    return f"L1 Exhibition: [{', '.join(text for _bar, text in sorted(placed))}]{owed}"
