"""Plan invariants for the EXHIBITION (fingerprints W2).

The ruling is "every certified combination, each offset, exactly once, in build order"
(bicinium_genre.md S2.1-S2.2, 2026-08-23/24). Three predicates make that falsifiable on the plan
rather than on the notes: nothing repeats, nothing is left owing, and nothing sits off its
station. Each raises ValueError naming the combination and the fix; each ships a must-reject
fixture.
"""
from __future__ import annotations

from common.domain import (
    TRAVEL_HOST_CAUSES,
    TRAVEL_STATION,
    Combination,
    EntrySpec,
    EpisodeSpec,
    ExhibitionLedger,
    GRAIL_DEVICE_TREATMENTS,
)

_ENTRY_STATIONS: dict[str, str] = {
    "first_arrival": "inversion",
    "far_point_pile": "pile",
    "peroration": "peroration",
    TRAVEL_STATION: "a travel host",
}


def validate_exhibition(
    *,
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    ledger: ExhibitionLedger | None,
) -> None:
    """Every W2 invariant, or the first failure named. Vacuous on `None` (a plan built without an
    exhibition -- the test DTOs and every non-imitative model)."""
    if ledger is None:
        return
    _each_combination_once(entries=entries, episodes=episodes)
    _ledger_placed(ledger=ledger, entries=entries, episodes=episodes)
    _station_honoured(ledger=ledger, entries=entries)


def _each_combination_once(
    *, entries: list[EntrySpec], episodes: list[EpisodeSpec],
) -> None:
    """EachCombinationOnce: no (treatment, delay) repeats among the grail devices, and no exchange
    interval is exhibited twice."""
    seen: set[tuple[str, object]] = set()
    for entry in entries:
        if entry.treatment not in GRAIL_DEVICE_TREATMENTS:
            continue
        key: tuple[str, object] = (entry.treatment, entry.delay)
        if key in seen:
            raise ValueError(
                f"the entry at bar {entry.bar} repeats {entry.treatment} at delay {entry.delay}: "
                f"the exhibition shows each certified combination ONCE (ruling 2026-08-23), so a "
                f"second one means the ledger was read without being marked")
        seen.add(key)
    intervals: list[int] = [
        ep.exchange_interval for ep in episodes if ep.exchange_interval is not None]
    if len(intervals) != len(set(intervals)):
        raise ValueError(
            f"the plan exhibits the voice exchanges {sorted(intervals)}: one interval appears "
            f"twice. `exchange_for_panel` hands each panel the NEXT owed interval and returns None "
            f"past the certified list -- it never cycles")


def _ledger_placed(
    *, ledger: ExhibitionLedger, entries: list[EntrySpec], episodes: list[EpisodeSpec],
) -> None:
    """LedgerPlaced: every combination the ledger holds reached the plan."""
    owed: tuple[Combination, ...] = ledger.unplaced()
    if not owed:
        return
    pile: int = sum(1 for e in entries if e.cause == "pile")
    panels: int = sum(1 for ep in episodes if ep.device)
    raise ValueError(
        f"the exhibition still owes {[(c.kind, c.station) for c in owed]} after planning: the "
        f"far-point pile holds {pile} entries and the walk gave {panels} episode(s). A certified "
        f"combination is never dropped -- lengthen the body, widen the far-point key area, narrow "
        f"the genre's deploy_exchange, or (a travelling stretto) give the development the hosts "
        f"`development_travel.travel_hosts` seats it on (L021)")


def _station_honoured(*, ledger: ExhibitionLedger, entries: list[EntrySpec]) -> None:
    """StationHonoured: an entry exhibiting a combination stands at that combination's station."""
    for entry in entries:
        if entry.combination is None:
            continue
        combo: Combination = ledger.combinations[entry.combination]
        expected: str | None = _ENTRY_STATIONS.get(combo.station)
        if expected is None:
            raise ValueError(
                f"the entry at bar {entry.bar} exhibits a {combo.station!r} combination "
                f"({combo.kind}), which is an EPISODE station: a voice exchange rides a panel, "
                f"never an entry")
        if combo.station == "far_point_pile" and entry.cause != expected:
            raise ValueError(
                f"the entry at bar {entry.bar} exhibits {combo.kind} at the far-point pile but is "
                f"caused {entry.cause!r}: the pile's combinations sit on its own entries "
                f"(development_placer's `pile` cause)")
        if combo.station == "peroration" and entry.cause != expected:
            raise ValueError(
                f"the entry at bar {entry.bar} exhibits the peroration's {combo.kind} but is "
                f"caused {entry.cause!r}: the peroration's offset (`exhibition_ledger._peroration_offset`) is the recap's")
        if combo.station == TRAVEL_STATION and entry.cause not in TRAVEL_HOST_CAUSES:
            raise ValueError(
                f"the entry at bar {entry.bar} exhibits a travelling {combo.kind} but is caused "
                f"{entry.cause!r}: a stretto the pile could not hold travels to a "
                f"{sorted(TRAVEL_HOST_CAUSES)} entry in another key, never an arrival or the pile")
        if combo.station == "first_arrival" and entry.cause != "arrival":
            raise ValueError(
                f"the entry at bar {entry.bar} exhibits the inversion but is caused "
                f"{entry.cause!r}: the inversion stands on the first non-home ARRIVAL, whose "
                f"constructed counter-line can plant the new key's root (#0368)")
