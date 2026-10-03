# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The weave search's small steps (weaver_algorithm.md sec 7), split from ``weaver_search`` for M008
(docs/Tier3_Design/nvoice_parts.md S10.6 item 153): the search's proven refusal ``Unplaceable``, the
march-gap arithmetic (``_end``, ``_next_chunk``), and ``recorded`` -- the record of a stretto the
search DEPLOYED (item 150, ``weave_deployed``).
"""
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import EntrySpec
from weave.weave_deployed import DeployedStretto, WovenBody
from weave.weave_note import Placed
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


def recorded(done: WovenBody | Unplaceable, coord: tuple, *, entries: list[EntrySpec],
             next_k: int) -> WovenBody | Unplaceable:
    """``done`` -- the result of the deeper assembly after ``_try`` accepted the candidate at
    ``coord`` -- with a MARCH recorded as planned or parity (``WovenBody.marches``), and with that candidate's
    stretto recorded on it when the candidate is a DEPLOYED
    stretto (a ``weaver_station.StrettoCoord``, which ``stretto_candidates`` yields and this step
    reads by name), prepended so the record stays in bar order. Anything else -- an
    ``Unplaceable``, a statement, march, inversion or exposition coordinate -- is returned
    unchanged.

    Only the entry branch of ``_assemble`` draws a stretto, calling ``_try`` with ``k + 1``, so the
    stretto's entry is ``entries[next_k - 1]``. The record is made only on the way back from a
    SUCCESSFUL deeper assembly, so a stretto the search drew and then backtracked out of is never
    recorded: the record names what the woven surface sounds."""
    if not isinstance(done, WovenBody):
        return done
    if coord[0] == _MARCH:
        return replace(done, marches=(isinstance(coord[3], tuple),) + done.marches)   # planned levels: a tuple
    if not isinstance(coord, StrettoCoord):
        return done
    entry: EntrySpec = entries[next_k - 1]
    assert entry.treatment == coord.kind, (
        f"the search deployed a {coord.kind} at the bar-{entry.bar} entry, which the plan treats as "
        f"{entry.treatment!r}: only a planned stretto / mirror-stretto station draws its own candidate")
    deployed: DeployedStretto = DeployedStretto(bar=entry.bar, lead=coord.lead,
                                                follower=coord.follower, delay=coord.delay)
    return replace(done, strettos=(deployed,) + done.strettos)
