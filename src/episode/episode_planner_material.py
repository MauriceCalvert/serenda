"""WHICH material an episode spins -- chosen by the gap's SEAMS -- and WHICH parts carry it.

The parts are the imitative Form's part rules (`planned_pair` over `common.imitative_parts`; nvoice_parts.md
S10.6 item 122): the lead, the part that did not lead the entry before it, and its follower, the lead's
companion -- read off the formation, no longer off the rank layout.

Two index clocks lived here until fingerprints W1: the skeleton source cycled by episode index
(`_SKELETON_CYCLE`, #0033) and the lead alternated on `gap_idx % 2`. Both produced a rotation
that no listener could account for, because neither asked what the gap was FOR. W1 replaced them
with the walked DEVICE -- and blind Bob's answer was that a clock had been traded for a CONSTANT:
every ground link took the same list, so consecutive links spun the same skeleton and differed
only by transposition, which is not difference (2026-09-19, invention C/1000).

The device is not enough because most gaps in a development are links, and every link has the same
device. What DOES differ, gap by gap, is the two SEAMS -- the statement the episode answers and the
statement it delivers -- and both are audible. So an episode spins the material of the seam it does
the most work at:

  1. it TOUCHES AN INVERSION -- the entry behind it or the entry in front of it is inverted:
     it stays with the inverted material, so the inversion is approached and left in its own
     terms. (W1 had the half of this rule that reads BACKWARDS only; the forward half is what
     separated two sequence panels that were otherwise the same thought at the fifth.)
  2. it DRIVES INTO A KEY ARRIVAL -- the travelling episode: it spins the FORTSPINNUNG, the
     spinning-out zone, which is the modulating device of the idiom;
  3. it DEPARTS A KEY ARRIVAL, or it is a two-voice PANEL -- the settling episode: the new key
     has just been stated, or the panel occupies its own span, and both confirm with the KADENZ
     zone (W1's panel rule, unchanged);
  4. anything else answers the HEAD with the head.

The preference lists fall through to whatever the pair actually yields (`extract_all_skeletons`
is a CAPABILITY set: a one-bar subject has no tail zone), so the choice is bounded by what exists,
never by a position in a cycle. W6's countersubject-led sources join the lists, not the conditions.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import EntrySpec, PANEL_DEVICES, PairedSkeleton
from common.domain_formation import Formation
from common.imitative_parts import companion, episode_lead

_HEAD_FIRST: tuple[str, ...] = ("kopfmotiv", "inverted_kopfmotiv", "kadenz", "fortspinnung")
_TAIL_FIRST: tuple[str, ...] = ("kadenz", "fortspinnung", "kopfmotiv", "inverted_kopfmotiv")
_INVERTED_FIRST: tuple[str, ...] = ("inverted_kopfmotiv", "kopfmotiv", "kadenz", "fortspinnung")
_SPUN_FIRST: tuple[str, ...] = ("fortspinnung", "kadenz", "kopfmotiv", "inverted_kopfmotiv")

_SOLO: str = "D.solo"
_INVERSION: str = "inversion"
_ARRIVAL: str = "arrival"        # common.domain_development.ENTRY_CAUSES: a key-journey arrival


@dataclass(frozen=True)
class GapSeams:
    """What an episode touches: the statement it answers, and the statement it delivers.

    A treatment is "" when there is no entry on that side -- the opening gap of a plan whose
    exposition has not been placed (a test DTO), and the last gap of a plan that ends on one."""
    previous_treatment: str
    next_treatment: str
    from_arrival: bool           # the statement behind it ESTABLISHED a new key
    into_arrival: bool           # the statement in front of it establishes one


def seams_of(*, previous_entry: EntrySpec | None, next_entry: EntrySpec | None) -> GapSeams:
    """The gap's two seams, read off the entries the plan already carries."""
    return GapSeams(
        previous_treatment="" if previous_entry is None else previous_entry.treatment,
        next_treatment="" if next_entry is None else next_entry.treatment,
        from_arrival=previous_entry is not None and previous_entry.cause == _ARRIVAL,
        into_arrival=next_entry is not None and next_entry.cause == _ARRIVAL,
    )


def preference_for(*, device: str, seams: GapSeams) -> tuple[str, ...]:
    """The skeleton sources this gap prefers, best first.

    The four rules are the module docstring's, in its order."""
    if _INVERSION in (seams.previous_treatment, seams.next_treatment):
        return _INVERTED_FIRST
    if seams.into_arrival:
        return _SPUN_FIRST
    if seams.from_arrival or (device in PANEL_DEVICES and device != _SOLO):
        return _TAIL_FIRST
    return _HEAD_FIRST


def skeleton_for(
    *,
    device: str,
    skeletons: dict[str, PairedSkeleton],
    previous_entry: EntrySpec | None,
    next_entry: EntrySpec | None,
) -> PairedSkeleton:
    """The first VIABLE source of this gap's preference list.

    `previous_entry` and `next_entry` are the hook W6's countersubject-led sources condition on;
    only the two seams' treatments and causes are read today."""
    seams: GapSeams = seams_of(previous_entry=previous_entry, next_entry=next_entry)
    order: tuple[str, ...] = preference_for(device=device, seams=seams)
    for source in order:
        if source in skeletons:
            return skeletons[source]
    assert False, (
        f"none of {list(order)} is a viable skeleton source for this pair (it yields "
        f"{sorted(skeletons)}); extract_all_skeletons guarantees at least one, so the preference "
        f"list for device {device!r} is missing a source name")


def planned_pair(*, formation: Formation, previous_entry: EntrySpec | None) -> tuple[int, int]:
    """The episode's (lead, follower), by the imitative Form's part rules (`common.imitative_parts`,
    nvoice_parts.md S10.6 item 122). The lead is the HAND-OFF -- the part that did NOT lead the entry
    before it (`episode_lead`: the foundation, unless the foundation led it, then the first part; the
    foundation with no entry before it) -- which is what makes an episode answer its statement instead of
    continuing it. The follower is the lead's companion (`companion`), planned once as
    `EpisodeSpec.follower_voice`."""
    lead: int = episode_lead(formation, None if previous_entry is None else previous_entry.lead_voice)
    return lead, companion(formation, lead)


def previous_entry_before(*, entries: list[EntrySpec], bar: int) -> EntrySpec | None:
    """The last entry starting strictly before *bar*, or None."""
    earlier: list[EntrySpec] = [e for e in entries if e.bar < bar]
    return max(earlier, key=lambda e: e.bar) if earlier else None


def next_entry_after(*, entries: list[EntrySpec], bar: int) -> EntrySpec | None:
    """The first entry starting at or after *bar*, or None -- the statement the gap DELIVERS."""
    later: list[EntrySpec] = [e for e in entries if e.bar >= bar]
    return min(later, key=lambda e: e.bar) if later else None
