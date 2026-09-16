"""The gesture FLOOR: does a composed SET of pieces sit inside Bach's gesture region?

A FLOOR, never a score (operator ruling 2026-07-11): it answers pass or fail for a SET and ranks
nothing, and the ear stays the judge of taste. It asks the question the ruler was promoted to
answer, "lands in a real composer's region, not generic limbo", as two conditions. Both were
measured on canonical.db before they were chosen (`docs/Tier3_Design/gesture_floor.md`):

  NEAREST  Bach's region is the composer region nearest the set's centre
           (`gesture_stats.membership`, every composer read as the corpus encodes it).
  INSIDE   the set's centre sits no farther from Bach's than the centre of Bach's own
           farthest catalogued genre sits from the rest of his music, every distance with the
           sampling scatter of both sets discounted, against Bach with his ornaments signed.

Neither is a floor alone, and the measurement is why. NEAREST passed Bach's own notes
re-ordered into scalar runs 200 times in 200: a nearest region exists however far off it is.
INSIDE cannot tell Telemann from Bach: his 20-piece sets sit inside Bach's genre spread, and
NEAREST is what refuses them.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from analysis.gesture.gesture_stats import Region, centroid, distance, membership, zscore

# The smallest set with a centre worth comparing -- a composed set, a Bach genre, a composer
# region. The floor's operating characteristics were measured at 10 to 25 pieces
# (gesture_floor.md S4); a smaller set was not measured, so it is refused, never judged.
MIN_SET: int = 10
BACH: str = "bach"


@dataclass(frozen=True)
class FloorVerdict:
    """The floor's answer and the evidence it rests on; never a ranking of pieces."""
    passed: bool
    ranked: tuple[tuple[str, float], ...]       # composer regions, nearest centre first
    shift: float                                # the set's centre from Bach's, scatter discounted
    bound: float                                # the farthest Bach genre from the rest of Bach
    genres: tuple[tuple[str, int, float], ...]  # (genre, movements, shift) that set the bound


def _scatter(*, rows: Region) -> float:
    """The expected squared error of a set's centroid: tr(S) / n, S the sample covariance."""
    centre = centroid(region=rows)
    spread = sum((row[j] - centre[j]) ** 2 for row in rows for j in range(len(centre)))
    return spread / (len(rows) - 1) / len(rows)


def centre_shift(*, sample: Region, region: Region) -> float:
    """How far apart two sets' CENTRES sit on their pooled z-scale, both sets' sampling scatter
    discounted: sqrt(max(0, |c_a - c_b|^2 - tr(S_a)/n_a - tr(S_b)/n_b)). Two sets of one music
    have a raw centroid distance equal to their scatter, not zero, and it shrinks as they grow,
    so a raw distance would judge a 10-piece genre farther from Bach than a 30-piece one."""
    a, b = zscore(regions=[sample, region])
    raw = distance(a=centroid(region=a), b=centroid(region=b)) ** 2
    return math.sqrt(max(0.0, raw - _scatter(rows=a) - _scatter(rows=b)))


def genre_shifts(*, bach: dict[int, list[float]],
                 genres: dict[int, str]) -> tuple[tuple[str, int, float], ...]:
    """Every catalogued genre holding at least MIN_SET of `bach`'s units, with how far its centre
    sits from the rest of Bach's. A withheld genre ('') is no genre and calibrates nothing."""
    unnamed = sorted(set(bach) - set(genres))
    assert not unnamed, f"genre_shifts: units {unnamed[:5]} carry no genre entry; read them all."
    members: dict[str, list[int]] = {}
    for unit in bach:
        members.setdefault(genres[unit], []).append(unit)
    shifts: list[tuple[str, int, float]] = []
    for genre, units in sorted(members.items()):
        if not genre or len(units) < MIN_SET:
            continue
        inside = set(units)
        rest = [vector for unit, vector in bach.items() if unit not in inside]
        shifts.append((genre, len(units),
                       centre_shift(sample=[bach[unit] for unit in units], region=rest)))
    assert shifts, (
        f"genre_shifts: no catalogued genre holds {MIN_SET} or more units, so Bach's own spread "
        f"cannot be measured and INSIDE has no bound. Is this Bach's whole two-voice region?")
    return tuple(shifts)


def judge(*, sample: Region, bach_raw: Region, bach_signed: dict[int, list[float]],
          genres: dict[int, str], composers: dict[str, Region]) -> FloorVerdict:
    """PASS exactly when NEAREST and INSIDE both hold for `sample` (module docstring)."""
    assert len(sample) >= MIN_SET, (
        f"judge: a set of {len(sample)} has no centre worth comparing; compose at least "
        f"{MIN_SET} pieces (the floor was measured at 10 to 25).")
    small = sorted(name for name, region in composers.items() if len(region) < MIN_SET)
    assert composers and BACH not in composers and not small, (
        f"judge: the roster must name other composers, each with {MIN_SET}+ two-voice pieces, "
        f"and never '{BACH}' (Bach is the region judged against); too small: {small}.")
    regions = dict(composers)
    regions[BACH] = bach_raw
    ranked = tuple(membership(sample=sample, regions=regions))
    calibration = genre_shifts(bach=bach_signed, genres=genres)
    bound = max(shift for _genre, _units, shift in calibration)
    shift = centre_shift(sample=sample, region=list(bach_signed.values()))
    return FloorVerdict(passed=ranked[0][0] == BACH and shift <= bound, ranked=ranked,
                        shift=shift, bound=bound, genres=calibration)
