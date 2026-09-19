"""WHICH material an episode spins, and WHICH voice leads it -- chosen by the gap's DEVICE.

Two index clocks lived here until fingerprints W1: the skeleton source cycled by episode index
(`_SKELETON_CYCLE`, #0033) and the lead alternated on `gap_idx % 2`. Both produced a rotation
that no listener could account for, because neither asked what the gap was FOR. Now the walked
device answers both:

  * a PANEL (`D.sequence.*`, `D.modulate`, `D.pedal`) spins the subject's TAIL -- a sequence runs
    on fortspinnung, which is what the zone is named for;
  * a LINK after an INVERSION entry stays with the inverted material -- continuity across the seam;
  * every other link, a `D.solo` and the dominant preparation answer the HEAD with the head.

The preference lists fall through to whatever the pair actually yields (`extract_all_skeletons`
is a CAPABILITY set: a one-bar subject has no tail zone), so the choice is bounded by what exists,
never by a position in a cycle.
"""
from __future__ import annotations

from common.domain import EntrySpec, LINK_DEVICE, PANEL_DEVICES, PREP_DEVICE, PairedSkeleton
from common.voice_layout import VoiceLayout

_HEAD_FIRST: tuple[str, ...] = ("kopfmotiv", "inverted_kopfmotiv", "kadenz", "fortspinnung")
_TAIL_FIRST: tuple[str, ...] = ("kadenz", "fortspinnung", "kopfmotiv", "inverted_kopfmotiv")
_INVERTED_FIRST: tuple[str, ...] = ("inverted_kopfmotiv", "kopfmotiv", "kadenz", "fortspinnung")

_SOLO: str = "D.solo"
_INVERSION: str = "inversion"


def preference_for(*, device: str, previous_treatment: str) -> tuple[str, ...]:
    """The skeleton sources this gap prefers, best first."""
    if device in PANEL_DEVICES and device != _SOLO:
        return _TAIL_FIRST
    if device == LINK_DEVICE and previous_treatment == _INVERSION:
        return _INVERTED_FIRST
    return _HEAD_FIRST


def skeleton_for(
    *,
    device: str,
    skeletons: dict[str, PairedSkeleton],
    previous_entry: EntrySpec | None,
    layout: VoiceLayout,
) -> PairedSkeleton:
    """The first VIABLE source of this device's preference list.

    `previous_entry` and `layout` are the hook W6's countersubject-led sources condition on; only
    the entry's treatment is read today."""
    _ = layout
    previous: str = "" if previous_entry is None else previous_entry.treatment
    order: tuple[str, ...] = preference_for(device=device, previous_treatment=previous)
    for source in order:
        if source in skeletons:
            return skeletons[source]
    assert False, (
        f"none of {list(order)} is a viable skeleton source for this pair (it yields "
        f"{sorted(skeletons)}); extract_all_skeletons guarantees at least one, so the preference "
        f"list for device {device!r} is missing a source name")


def lead_for_gap(*, previous_entry: EntrySpec | None, layout: VoiceLayout) -> int:
    """The voice that leads this episode: the one that did NOT lead the entry before it.

    The hand-off is what makes an episode answer its statement instead of continuing it. With no
    preceding entry (the opening gap of a plan whose exposition has not been placed -- a test DTO)
    the bass leads, as the old clock's even index did."""
    if previous_entry is None:
        return layout.bass
    return layout.top if previous_entry.lead_voice == layout.bass else layout.bass


def previous_entry_before(*, entries: list[EntrySpec], bar: int) -> EntrySpec | None:
    """The last entry starting strictly before *bar*, or None."""
    earlier: list[EntrySpec] = [e for e in entries if e.bar < bar]
    return max(earlier, key=lambda e: e.bar) if earlier else None
