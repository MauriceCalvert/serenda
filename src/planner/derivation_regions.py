"""The derivation prelude's REGION structure -- the whole-piece constraint layer (ruling 2026-07-21).

A pure function of the body length and the mined region shares: OPENING (state + echo), DEVELOPMENT
(grow the tree over a fifths walk), RETURN (recall the pool in the dominant), REPRISE (home), CODA (the
diminished drive), and the home->dominant departure bar. Shared by the key journey's anchoring and by
`derivation_scheduler.build_derivation_ledger`, so the tonal plan and the derivation plan cannot drift
(L017). Split out of derivation_scheduler (M008, S1.0 C6b); the constraints generalise, the transform
figures are per-Form.
"""
from dataclasses import dataclass

from planner.key_planner import key_at_bar

_CODA_FRAC: float = 0.18             # the drive into the cadence (926: 39-42 of 48)
_RETURN_FRAC: float = 0.13           # mined return-region share of the body
_MIN_CODA_BARS: int = 4
_MIN_RETURN_BARS: int = 2
_REPRISE_BARS: int = 2               # the reprise restates the opening (bar1) over 2 bars
_OPENING_BARS: int = 4               # state A + echo + state B + seq B
_MIN_HOME_DEV_BARS: int = 2          # keep >= 2 development bars each side of the departure
# The home->dominant departure: mined from the D-minor little preludes (bach.db 926/935/940),
# which leave the home key ~0.19-0.38 of the way in and keep the dominant the tonal centre
# through the middle, returning home ~0.80. 0.35 states the tonic solidly before departing.
_DEPART_FRAC: float = 0.35
_MIN_BODY_BARS: int = 12             # opening(2) + development + return + reprise(2) + coda(>=4)


@dataclass(frozen=True)
class DerivationRegions:
    """The derivation prelude's region boundaries + the modulation-departure bar."""
    dev_end:       int   # last DEVELOPMENT bar
    ret_start:     int   # first RETURN bar (dev_end + 1)
    ret_end:       int   # last RETURN bar
    reprise_start: int   # first REPRISE bar (ret_end + 1) == the home-return key boundary
    dom_start:     int   # the home->dominant departure bar (a DEVELOPMENT bar)


def derivation_regions(*, body_end: int) -> DerivationRegions:
    """Region boundaries + the departure bar for a ``body_end``-bar derivation body."""
    assert body_end >= _MIN_BODY_BARS, (
        f"derivation prelude: {body_end} body bars cannot host opening(2) + development "
        f"+ return + reprise(2) + coda(>=4); ask for >= 14 total bars."
    )
    # A mined SHARE of the body's bars is a bar count: the fractions are unitless shares of bars.
    coda_len: int = max(_MIN_CODA_BARS, round(body_end * _CODA_FRAC))  # lawcheck: L028 a mined share of the body's bars
    ret_len: int = max(_MIN_RETURN_BARS, round(body_end * _RETURN_FRAC))  # lawcheck: L028 a mined share of the body's bars
    dev_end: int = body_end - coda_len - _REPRISE_BARS - ret_len
    ret_start: int = dev_end + 1
    ret_end: int = dev_end + ret_len
    reprise_start: int = ret_end + 1
    # Depart into the dominant ~_DEPART_FRAC through the body, clamped to keep >= 2 home
    # development bars before it AND >= 2 dominant development bars after it. When the
    # development is too short to host a mid-departure, the RETURN region is the dominant
    # excursion (the recall span).
    lo: int = _OPENING_BARS + _MIN_HOME_DEV_BARS + 1
    hi: int = dev_end - _MIN_HOME_DEV_BARS
    raw: int = round(body_end * _DEPART_FRAC)  # lawcheck: L028 a mined share of the body's bars
    dom_start: int = min(max(raw, lo), hi) if hi >= lo else ret_start
    return DerivationRegions(
        dev_end=dev_end, ret_start=ret_start, ret_end=ret_end,
        reprise_start=reprise_start, dom_start=dom_start,
    )


def assert_return_in_one_away_key(*, regions: DerivationRegions, key_journey: list[tuple[int, str]]) -> None:
    """The RETURN region sits wholly in ONE non-home key area: the dominant excursion."""
    home_key: str = key_journey[0][1]
    first: str = key_at_bar(key_journey=key_journey, bar=regions.ret_start)
    last: str = key_at_bar(key_journey=key_journey, bar=regions.ret_end)
    assert first == last != home_key, (
        f"derivation prelude: the RETURN region [{regions.ret_start},{regions.ret_end}] must sit wholly in "
        f"ONE non-home key area (the dominant excursion), but the journey {key_journey} keys it "
        f"{first!r}..{last!r} (home {home_key!r})."
    )
