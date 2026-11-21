"""Placement of the final imitative entry before the cadence."""

from common.constants import DOMINANT_PREP_BARS_FINAL, DOMINANT_PREP_BARS_INTERMEDIATE
from common.domain import CadenceSpec


def _recap_bar(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    entry_bars: int,
    closing_episode_bars: int = 0,
) -> int:
    """The bar the climactic peroration lands on -- the RECAP.

    It is the tonic RETURN (the last home-key arrival), so the final statement
    sounds fully in the home key and never straddles the last tour key into the
    close (the #0167 straddle: a Dm stretto over a C grid clangs). But it is never
    earlier than the standard pre-cadential slot (a home key that returns early
    still earns its full dominant preparation) nor later than the slot that still
    reserves one prep bar before the cadence (#0035). Both the development span's
    upper bound and the peroration placement read this ONE bar, so the journey's
    tonic return and the climax can never disagree."""
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    final_start: int = final_cadence.bar - final_cadence.bars + 1
    home_key: str = key_journey[0][1]
    tonic_return: int = max((b for b, k in key_journey if k == home_key), default=1)
    if closing_episode_bars:
        recap_bar: int = final_start - entry_bars - closing_episode_bars
        assert recap_bar > tonic_return, "The tonic-return area needs room before the final stretto and closing episode"
        return recap_bar
    standard_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_FINAL
    latest_slot: int = final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE
    return min(max(tonic_return, standard_slot), latest_slot)
