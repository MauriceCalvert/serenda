# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The weave search's small steps (weaver_algorithm.md sec 7), split from ``weaver_search`` for M008
(docs/Tier3_Design/nvoice_parts.md S10.6 item 153): the search's proven refusal ``Unplaceable``, the
march-gap arithmetic (``_end``, ``_next_chunk``), and ``recorded`` -- the realisation record of each accepted block,
the deployed strettos included (item 150, ``weave_deployed``; plan_fidelity_spec.md S4).
"""
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_deployed import WovenBody
from weave.weave_note import Placed
from weave.weave_record import owned, silence_edits, spelling_row, stamp_row
from weave.weave_record_entry import entry_row
from weave.weave_stamp import WovenStamp
from weave.weave_station_key import station_key
from weave.weaver_key import level_for_key
from weave.weaver_station import StrettoCoord

_MAX_MARCH_COPIES: int = 4        # a stepped march leaves the register beyond this (the reference's ceiling)
_MARCH: str = "march"             # a march candidate's coordinate kind (weaver_episode.march_candidates)


@dataclass(frozen=True)
class Unplaceable:
    """The search's proven refusal: the fixed ``station`` has no candidate under any prefix, so the
    itinerary has no assembly at all. It is not ``None``, so it returns through every ``_try`` at
    once, drawing no further candidate."""
    station: str


def _end(placed: list[Placed]) -> Fraction:
    """The latest note-off in ``placed`` -- the real end of the material, which drives the next gap
    (a stretto/delayed treatment occupies MORE than one bar, a breath LESS, so the plan's bar count
    cannot be trusted for episode placement)."""
    return max((p.off for p in placed), default=Fraction(0))


def _next_chunk(cursor: Fraction, target: Fraction, half: Fraction) -> tuple[Fraction, int] | None:
    """The next march chunk ``(onset, copies)`` filling toward ``target``, END-ANCHORED so the last
    chunk abuts ``target`` and any sub-half-bar remainder is a breath at the START (after the previous
    block), never a dead gap before the entry. ``None`` when under a half-bar-pair remains -- too
    small to march, so the caller places the entry (a breath at most a minim, absorbed by its seat)."""
    total: int = int((target - cursor) / half)
    if total < 2:
        return None
    onset: Fraction = target - total * half
    copies: int = min(_MAX_MARCH_COPIES, total)
    if total - copies == 1:
        copies -= 1
    return onset, copies


def _with_block(done: WovenBody, coord: tuple, *, entries: list[EntrySpec], next_k: int, block: list[Placed],
                heard: list[Placed], cx: WeaveComplex, grid: HarmonicGrid | None,
                stamps: tuple[WovenStamp, ...]) -> WovenBody:
    """*done* with the accepted block's realisation rows (``weave_record``): its spelling as drawn, its presence-rest
    edits, and the row of the planned entry or interior cadence it placed (a march chunk places neither)."""
    mine: list[Placed] = owned(heard, coord, bar=entries[next_k - 1].bar, block=block)
    rows: dict = {"spellings": (spelling_row(block, mine),) + done.spellings,
                  "edits": silence_edits(block, heard, grid) + done.edits}
    if coord[0] == "stamp":
        return replace(done, stamps=(stamp_row(coord, mine, stamps, cx.parts.order),) + done.stamps, **rows)
    if coord[0] == _MARCH:
        return replace(done, **rows)
    entry: EntrySpec = entries[next_k - 1]
    onset: Fraction = (entry.bar - 1) * Fraction(cx.metre[0], cx.metre[1])
    want: int = level_for_key(station_key(grid=grid, onset=onset, home_key=cx.key), entry.local_key)
    return replace(done, entries=(entry_row(coord, entry=entry, heard=mine, want=want, cx=cx),) + done.entries, **rows)


def recorded(done: WovenBody | Unplaceable, coord: tuple, *, entries: list[EntrySpec],
             next_k: int, block: list[Placed], heard: list[Placed], cx: WeaveComplex, grid: HarmonicGrid | None,
             stamps: tuple[WovenStamp, ...]) -> WovenBody | Unplaceable:
    """``done`` -- the result of the deeper assembly after ``_try`` accepted the candidate at ``coord`` -- with the
    accepted block's realisation rows (``_with_block``: its spelling, its presence-rest edits, and the row of the
    planned entry or interior cadence it placed, prepended so the rows stay in time order) and, for a MARCH, the march
    recorded as planned or parity (``WovenBody.marches``). An ``Unplaceable`` is returned unchanged.

    A DEPLOYED stretto is recorded by its entry row (its lead, follower and delay, read off the ``weaver_station.
    StrettoCoord``), which ``WovenBody.strettos`` reads. Only the entry branch of ``_assemble`` draws a stretto,
    calling ``_try`` with ``k + 1``, so the stretto's entry is ``entries[next_k - 1]``, and it must be planned as that
    stretto kind. The record is made only on the way back from a SUCCESSFUL deeper assembly, so a block the search drew
    and then backtracked out of is never recorded: the record names what the woven surface sounds."""
    if not isinstance(done, WovenBody):
        return done
    assert not isinstance(coord, StrettoCoord) or entries[next_k - 1].treatment == coord.kind, (
        f"the search deployed a {coord[0]} at the bar-{entries[next_k - 1].bar} entry, which the plan treats as "
        f"{entries[next_k - 1].treatment!r}: only a planned stretto / mirror-stretto station draws its own candidate")
    done = _with_block(done, coord, entries=entries, next_k=next_k, block=block, heard=heard, cx=cx, grid=grid,
                       stamps=stamps)
    return replace(done, marches=(isinstance(coord[3], tuple),) + done.marches) if coord[0] == _MARCH else done
