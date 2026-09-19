"""Plan invariants for the CAUSED development (fingerprints W1).

Every development entry carries a cause, every episode a device, every key arrival is stated by
an entry, and the bar before an arrival belongs to an episode. Those four are what the retired
grid could not promise: it placed entries on a clock and then moved the journey onto them, so an
arrival could land inside an episode (#0468) and an entry could abut a key change with no seam.

Each predicate raises ValueError naming the bar and the fix; each ships a must-reject fixture.
"""
from __future__ import annotations

from common.domain import (
    CadenceSpec,
    DevelopmentPlan,
    ENTRY_CAUSES,
    EntrySpec,
    EpisodeSpec,
)


def validate_development(
    *,
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    development: DevelopmentPlan,
) -> None:
    """Every W1 invariant, or the first failure named."""
    _every_entry_caused(entries=entries, episodes=episodes)
    _no_orphan_boundary(entries=entries)
    _every_arrival_stated(
        entries=entries, key_journey=key_journey, development=development)
    _arrival_preceded_by_episode(
        episodes=episodes, cadences=cadences, key_journey=key_journey,
        development=development)


def _span(development: DevelopmentPlan) -> range:
    last = development.blocks[-1]
    return range(development.blocks[0].start_bar, last.start_bar + last.bars)


def _every_entry_caused(
    *, entries: list[EntrySpec], episodes: list[EpisodeSpec],
) -> None:
    """EveryEntryCaused: no entry without a cause, no episode without a device."""
    for entry in entries:
        if entry.cause not in ENTRY_CAUSES or not entry.cause:
            raise ValueError(
                f"the entry at bar {entry.bar} carries cause {entry.cause!r}, which is not one of "
                f"{sorted(ENTRY_CAUSES)}: every entry is placed BY something "
                f"(planner.development_placer), and an uncaused entry is the retired grid's clock "
                f"coming back")
    for episode in episodes:
        if not episode.device:
            raise ValueError(
                f"the episode at bar {episode.start_bar} carries no device: every gap realises a "
                f"walked block, a ground link or the dominant preparation "
                f"(DevelopmentPlan.device_at_gap)")


def _no_orphan_boundary(*, entries: list[EntrySpec]) -> None:
    """NoOrphanBoundary: the exposition's entries are caused `exposition`, and the plan has exactly
    one `peroration`."""
    perorations: list[EntrySpec] = [e for e in entries if e.cause == "peroration"]
    if len(perorations) != 1:
        raise ValueError(
            f"the plan carries {len(perorations)} peroration entries (bars "
            f"{[e.bar for e in perorations]}): the recap is one entry, at the tonic return "
            f"(entry_planner_spans._append_peroration_entry)")
    opening: list[EntrySpec] = [e for e in entries if e.cause == "exposition"]
    if not opening or min(e.bar for e in entries) != min(e.bar for e in opening):
        raise ValueError(
            f"the plan's first entry (bar {min(e.bar for e in entries)}) is not an exposition "
            f"entry: the exposition states the subject once per voice from bar 1 before any "
            f"development cause")


def _every_arrival_stated(
    *,
    entries: list[EntrySpec],
    key_journey: list[tuple[int, str]],
    development: DevelopmentPlan,
) -> None:
    """EveryArrivalStated: every key arrival inside the development is an `arrival` entry bar."""
    span: range = _span(development)
    arrivals: set[int] = {bar for bar, _key in key_journey if bar in span}
    stated: set[int] = {e.bar for e in entries if e.cause == "arrival"}
    missing: set[int] = arrivals - stated
    if missing:
        raise ValueError(
            f"key arrival(s) at bar(s) {sorted(missing)} are not stated by an entry: a new key is "
            f"ESTABLISHED by a statement in it, so every arrival inside the development span "
            f"{span.start}-{span.stop - 1} begins a block and takes the block's first entry "
            f"(development_placer). Entry bars caused `arrival`: {sorted(stated)}")


def _arrival_preceded_by_episode(
    *,
    episodes: list[EpisodeSpec],
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    development: DevelopmentPlan,
) -> None:
    """ArrivalPrecededByEpisode: the bar before every interior arrival is a JOINT -- an episode
    or an interior cadence -- never another entry.

    W3's seam pivot is carried by whatever runs into the arrival, so an entry abutting a key
    change leaves it nothing to pivot on, and the two entries would state two keys with no joint
    between them. A cadence is the stronger joint of the two, so it counts."""
    span: range = _span(development)
    owned: set[int] = {
        bar for ep in episodes for bar in range(ep.start_bar, ep.start_bar + ep.bars)}
    owned |= {
        bar for c in cadences for bar in range(c.bar - c.bars + 1, c.bar + 1)}
    for bar, key in key_journey:
        if bar not in span or bar - 1 < 1 or bar - 1 in owned:
            continue
        raise ValueError(
            f"the bar before the {key} arrival at bar {bar} is not episode-owned: a ground "
            f"block's last cell absorbs the remainder so it ENDS on an episode "
            f"(development_cells.trade_cells), which is what the key seam pivots on. Blocks: "
            f"[{', '.join(f'{b.device}:{b.bars}@{b.start_bar}' for b in development.blocks)}]; "
            f"episode bars: {sorted(owned)}")
