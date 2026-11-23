"""Admit the strict canon's keys against its bound dux and comes before the seeded draw."""

from brief.brief_resolver_instrument import InstrumentResolution
from canon.canon_band import playable_home_keys
from common.domain_canon import CanonLock
from driver_scoring import scoring_from_formation


def canon_home_keys(*, lock: CanonLock | None, instrument: InstrumentResolution,
                    keys: list[str], requested: str | None) -> list[str]:
    if lock is None or instrument.binding is None:
        return keys
    scoring = scoring_from_formation(instrument.binding)
    if requested is not None and requested != "auto":
        assert playable_home_keys(scoring=scoring, lock=lock, keys=[requested]), (
            f"{instrument.consort} cannot play the strict canon in {requested}. "
            "Choose Auto for home key or select another consort.")
        return keys
    eligible = playable_home_keys(scoring=scoring, lock=lock, keys=keys)
    assert eligible, (f"{instrument.consort} cannot play the strict canon in the affect's keys {keys}. "
                      "Choose another affect or consort.")
    return eligible

