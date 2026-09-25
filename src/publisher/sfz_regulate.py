"""REGULATE an SFZ rank: set each sample's level so every key of the rank sounds equally loud.

An organ builder regulates a rank so that no pipe stands out of the line and the treble is not
buried; a sample set carries whatever level each recording happened to have. The house organ
(VCSL "Renaissance Organ - Full", operator ruling 2026-09-25) spread 6.7 dB across its keys, the
top octave 5 dB under the tenor, so a melody above D6 sank under the left hand (operator: "the
high notes are very quiet compared to the bass drone"; measured 2026-09-25).

The organ is velocity-flat (``amp_veltrack=0``) and plays each sample from its ``offset`` at its
``volume=``, so a region's loudness is its sample's loudness plus that ``volume``, and the fix is
the ``volume`` itself. ``regulation_trims`` takes each sample's measured loudness (IO, in the
tool: tools/regulate_sfz.py) and returns the trim that brings it to the rank's median (committed
as data: publisher.regulation_record); ``regulate``
adds each trim to every region playing that sample, keeping every other line verbatim. A region
whose sample has no measurement, or a measurement for a sample no region plays, is refused: a
partial regulation leaves the rank uneven in a way the file no longer shows.
"""
from collections.abc import Mapping
from statistics import median

from publisher.sfz_blocks import sfz_blocks, sfz_opcodes, sfz_text

_DECIMALS: int = 2           # a trim, in dB: a hundredth is far below what an ear hears
_VOLUME_DECIMALS: int = 6    # a written volume=, as the VCSL patches write theirs
_VOLUME: str = "volume"


def regulation_trims(loudness: Mapping[str, float]) -> dict[str, float]:
    """The dB each sample's level moves by so every sample sounds at the rank's median loudness."""
    assert loudness, "no sample was measured, so there is no rank to regulate"
    target: float = median(loudness.values())
    return {sample: round(target - level, _DECIMALS) for sample, level in loudness.items()}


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
    """*text* with every region's ``volume`` moved by its sample's trim, headed by the ``//``
    comment lines of *generated_note*."""
    blocks: list[list[str]] = sfz_blocks(text)
    played: set[str] = {sfz_opcodes(b).get("sample", "") for b in blocks[1:] if b[0] == "<region>"}
    assert played, "the SFZ text has no <region>, so there is nothing to regulate"
    stale: set[str] = set(trims) - played
    assert not stale, (
        f"trims for {sorted(stale)}, which no region of this patch plays: the measurement is of "
        f"another patch")
    out: list[list[str]] = [_trimmed(b, trims) if b[0] == "<region>" else b for b in blocks]
    return sfz_text(generated_note, out)
