"""THE SPREAD: which key area each walked panel goes to (W1 layout settle, LS2.2).

The greedy fill it replaces took the first area first: 4 of 5 walked devices in duetto G/1, and 26
of 35 over the five-seed panels, sat in the home key's opening area. Bach does the opposite. His
sequences fall where the bars are (fact 1: run starts by third 10 / 8 / 7 on the inventions, and
the first held area holds 8 of 22 runs on 0.308 of the bars), no key area holds three (fact 2: 0
of 174), and after the exposition the home key holds no device of its own (fact 3: 8 of 8 opening
runs are TRANSITIONS into the first arrival, and 26 of 34 works put nothing there at all).

So, in order:

  * CAPS. An area SEATS `(len - opener) // minimum` of the smallest panels beside its opening
    ground (`opener` is the pile's own floor at the far point when the ledger owes one). Its cap
    is that, held to `area_max` (fact 2); the HOME area -- the development's first -- is held to
    `home_max` (fact 3) when the walk's first panel is a sequence, and to 0 otherwise.
  * APPORTION (divisor, D'Hondt). Each panel in turn goes to the area that would have the most
    bars per panel once it holds it, among the areas still under their cap; ties go to the LATER
    area, which leans away from the home key Bach leaves empty. No area with room: a rejected draw.
  * SLICE. The walk is cut in order: a panel goes to the first area, from the current one on, with
    quota left, and when an area's quota fills the pointer moves on, so the grounds walked after it
    OPEN the next area. Every seam inside an area is therefore a walked transition, and the home
    area's panel is its LAST block -- fact 3's transition, ending on the bar before the arrival.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from fractions import Fraction

from common.domain import GROUND_DEVICES
from planner.development_panels import PanelCorpus

# The devices fact 3's home-area transition is: a floor-3 SEQUENCE run crossing into the first
# arrival. A modulate, pedal or solo there is a device the home key holds of its own (0 of 8).
_SEQUENCES: frozenset[str] = frozenset({"D.sequence.down", "D.sequence.up"})


def panel_caps(
    *, segments: list[range], devices: tuple[str, ...], far_point: int | None, minimum: int,
    pile_opener: int, corpus: PanelCorpus,
) -> list[int]:
    """How many panels each key area may hold. *pile_opener* is the far point's opening ground
    when the ledger owes a pile there (its floor of entries plus an episode), else `minimum`."""
    panels: list[str] = [d for d in devices if d not in GROUND_DEVICES]
    home_takes: int = corpus.home_max if panels and panels[0] in _SEQUENCES else 0
    out: list[int] = []
    for index, segment in enumerate(segments):
        opener: int = pile_opener if segment.start == far_point else minimum
        # An area shorter than its opener seats no panel; the fit check refuses it outright.
        seat: int = (len(segment) - opener) // minimum if len(segment) >= opener else 0
        cap: int = min(seat, corpus.area_max)
        out.append(min(cap, home_takes) if index == 0 else cap)
    return out


def apportion(*, segments: list[range], caps: list[int], panels: int) -> list[int] | None:
    """Each area's panel QUOTA by the divisor rule, or None when the areas cannot seat *panels*."""
    assert len(caps) == len(segments), f"{len(caps)} caps for {len(segments)} key areas"
    quotas: list[int] = [0] * len(segments)
    for _panel in range(panels):
        open_areas: list[int] = [i for i in range(len(segments)) if quotas[i] < caps[i]]
        if not open_areas:
            return None
        # The most bars per panel once it holds one more; the tuple's second key breaks a tie
        # toward the LATER area.
        chosen: int = max(
            open_areas, key=lambda i: (Fraction(len(segments[i]), quotas[i] + 1), i))
        quotas[chosen] += 1
    return quotas


def slices(*, devices: tuple[str, ...], quotas: list[int]) -> list[range]:
    """Each area's CONTIGUOUS slice of the walk, as a range of walk positions (the pointer rule).
    Leading grounds stay in the home area; an area may take an empty slice."""
    assert sum(quotas) == sum(1 for d in devices if d not in GROUND_DEVICES), (
        f"quotas {quotas} do not seat the walk's panels {list(devices)}")
    owner: list[int] = []
    area: int = 0
    filled: list[int] = [0] * len(quotas)
    for device in devices:
        if device in GROUND_DEVICES:
            owner.append(area)
            continue
        while filled[area] >= quotas[area]:
            area += 1
        owner.append(area)
        filled[area] += 1
        if filled[area] == quotas[area] and area + 1 < len(quotas):
            area += 1
    return [range(bisect_left(owner, i), bisect_right(owner, i)) for i in range(len(quotas))]
