"""REGULATE an SFZ rank: set each sample's level so the rank sounds even from key to key.

An organ builder regulates a rank so that no pipe stands out of the line and the treble is not
buried; a sample set carries whatever level each recording happened to have. The house organ
(VCSL "Renaissance Organ - Full", operator ruling 2026-09-25) spread 6.7 dB across its keys, the
top octave 5 dB under the tenor, so a melody above D6 sank under the left hand (operator: "the
high notes are very quiet compared to the bass drone"; measured 2026-09-25).

A region's loudness is its sample's loudness plus its ``volume=``, so the fix is the ``volume``
itself. ``regulation_trims`` takes each sample's measured loudness and its key (IO, in the tool:
tools/regulate_sfz.py) and returns the trim that brings it to the rank's TARGET (committed as
data: publisher.regulation_record):

- ``median`` -- every sample at the rank's median loudness: the organ, regulated flat by design;
- ``curve`` -- every sample onto the rank's REGISTER CURVE, so every jump and bump between
  neighbouring samples goes and the rank keeps its register: a harpsichord's softer bass and
  thinner top, a recorder's weak low notes. A jump between neighbouring samples is almost always a
  recording artefact; a register trend may be the instrument's character, and is the operator's
  call by ear, never flattened by default (2026-09-25, tools/measure_key_evenness.py);
- ``rise`` -- every sample onto a straight line rising ``Rise.rise_db`` from the rank's lowest key
  to its highest, through an ABSOLUTE ``Rise.anchor_lufs`` at its middle: a family of ranks
  regulated to one anchor, its register trend set by ruling. The VCSL recorders rose 15-20 dB
  across their ranges, so the upper parts of a quartet drowned the lower (operator 2026-10-03;
  data/tuning/balance/recorder_quartet.yaml).

The register curve is the least-squares parabola through every sample's loudness by key, fitted
again without any sample more than ``SAMPLE_JUMP_DB`` off the first fit: a parabola because a
register rises, falls or ARCHES (the English harpsichord is loudest in its middle, -30 LUFS in the
bass, -21 in the tenor, -27 at the top) and a straight line would cut an arch's middle and lift
its ends; the second fit because the samples a regulation exists to move -- the lute stop's top
two, 7 dB down -- would otherwise drag the curve toward themselves.

``regulate`` adds each trim to every region STRUCK with that sample, keeping every other line
verbatim. A release-triggered region (a harpsichord's damper) is its own recording and is left as
it is. A struck region whose sample has no trim, or a trim for a sample no struck region plays, is
refused: a partial regulation leaves the rank uneven in a way the file no longer shows.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from statistics import median

import numpy as np

from common.constants import SAMPLE_JUMP_DB
from publisher.sfz_blocks import sfz_blocks, sfz_opcodes, sfz_text
from publisher.sfz_regions import sfz_regions

REGULATION_TARGETS: tuple[str, ...] = ("median", "curve", "rise")
RELEASE_TRIGGERS: frozenset[str] = frozenset({"release", "release_key"})
_CURVE_DEGREE: int = 2       # a parabola: a register that rises, falls or arches, nothing finer
_DECIMALS: int = 2           # a trim, in dB: a hundredth is far below what an ear hears
_VOLUME_DECIMALS: int = 6    # a written volume=, as the VCSL patches write theirs
_VOLUME: str = "volume"


def _register_curve(keys: list[int], levels: list[float]) -> np.ndarray:
    """The parabola through *levels* by *keys*, fitted again without the samples off the first."""
    first: np.ndarray = np.polyfit(keys, levels, _CURVE_DEGREE)
    kept: list[int] = [i for i, (k, v) in enumerate(zip(keys, levels))
                       if abs(float(np.polyval(first, k)) - v) <= SAMPLE_JUMP_DB]
    assert 2 * len(kept) > len(keys) and len({keys[i] for i in kept}) > _CURVE_DEGREE, (
        f"{len(keys) - len(kept)} of {len(keys)} samples stand more than {SAMPLE_JUMP_DB} dB off "
        f"the rank's register curve: the rank has no curve to regulate to, only scatter")
    return np.polyfit([keys[i] for i in kept], [levels[i] for i in kept], _CURVE_DEGREE)


@dataclass(frozen=True)
class Rise:
    """The ``rise`` target's two terms: the rank rises *rise_db* in a straight line from its lowest
    sample key to its highest, and sounds *anchor_lufs* at its middle key. The anchor is ABSOLUTE, so
    ranks regulated to one anchor sound alike in their own middles -- a FAMILY regulated together
    (the recorders, operator 2026-10-03: "a little" natural rise, about 6 dB, bottom to top; the
    patch-to-patch offsets folded in, data/tuning/balance/recorder_quartet.yaml)."""
    rise_db: float
    anchor_lufs: float


def _rise_level(rise: Rise, key: int, low: int, high: int) -> float:
    return rise.anchor_lufs + rise.rise_db * ((key - (low + high) / 2) / (high - low))


def regulation_trims(loudness: Mapping[str, float], keys: Mapping[str, int],
                     target: str, rise: Rise | None = None) -> dict[str, float]:
    """The dB each sample's level moves by so it sounds at the rank's *target*: the median of
    every sample's loudness, the register curve through loudness by *keys* (each sample's
    ``pitch_keycenter``), or the straight *rise* line (``Rise``), which only the ``rise`` target takes."""
    assert loudness, "no sample was measured, so there is no rank to regulate"
    assert target in REGULATION_TARGETS, f"regulation target {target!r} is not one of {REGULATION_TARGETS}"
    assert (rise is not None) == (target == "rise"), (
        f"target {target!r} with rise {rise!r}: the rise target takes its Rise terms, no other does")
    assert set(keys) == set(loudness), (
        f"samples {sorted(set(keys) ^ set(loudness))} have a loudness or a key but not both")
    samples: list[str] = list(loudness)
    if rise is not None:
        low, high = min(keys.values()), max(keys.values())
        assert high > low, f"a rise needs two sample keys, the rank has only {low}"
        return {s: round(_rise_level(rise, keys[s], low, high) - loudness[s], _DECIMALS) for s in samples}
    if target == "median":
        level: float = median(loudness.values())
        return {s: round(level - loudness[s], _DECIMALS) for s in samples}
    curve: np.ndarray = _register_curve([keys[s] for s in samples], [loudness[s] for s in samples])
    return {s: round(float(np.polyval(curve, keys[s])) - loudness[s], _DECIMALS) for s in samples}


def _trimmed(region: list[str], trims: Mapping[str, float]) -> list[str]:
    ops: dict[str, str] = sfz_opcodes(region)
    sample: str = ops.get("sample", "")
    assert sample in trims, (
        f"region {region} plays {sample!r}, which has no measured level: regulate the whole rank, "
        f"every sample of it measured")
    volume: str = f"{_VOLUME}={float(ops.get(_VOLUME, 0.0)) + trims[sample]:.{_VOLUME_DECIMALS}f}"
    if _VOLUME not in ops:
        return [region[0], volume, *region[1:]]
    return [volume if line.split("=", 1)[0] == _VOLUME else line for line in region]


def regulate(text: str, trims: Mapping[str, float], generated_note: str) -> str:
    """*text* with every struck region's ``volume`` moved by its sample's trim, headed by the
    ``//`` comment lines of *generated_note*."""
    blocks: list[list[str]] = sfz_blocks(text)
    struck: list[bool] = [r.get("trigger", "attack") not in RELEASE_TRIGGERS for r in sfz_regions(text)]
    regions: list[list[str]] = [b for b in blocks[1:] if b[0] == "<region>"]
    assert regions, "the SFZ text has no <region>, so there is nothing to regulate"
    assert len(regions) == len(struck), "the two SFZ readers disagree on the patch's regions"
    played: set[str] = {sfz_opcodes(b).get("sample", "") for b, s in zip(regions, struck) if s}
    stale: set[str] = set(trims) - played
    assert not stale, (
        f"trims for {sorted(stale)}, which no struck region of this patch plays: the measurement "
        f"is of another patch")
    strikes = iter(struck)
    out: list[list[str]] = [blocks[0], *(   # the leading comments, empty when the patch has none
        (_trimmed(b, trims) if next(strikes) else b) if b[0] == "<region>" else b
        for b in blocks[1:])]
    return sfz_text(generated_note, out)
