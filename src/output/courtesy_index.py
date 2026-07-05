"""Per-bar note index and key-cancellation index for courtesy assignment.

`by_bar` groups the sounding notes of a stream by their bar (rests skipped),
carrying the stream position so the courtesy pass can look back within a bar.
`region_start_keys` precomputes, per bar that opens a new key region, the
letters that region change cancels (the T4 trigger of notation_output.md S4.3).
"""

from output.key_notation import cancelled_letters
from output.score_types import NotatedNote, ScoreHeader


def by_bar(*, notes: tuple[NotatedNote, ...]) -> dict[int, list[int]]:
    bars: dict[int, list[int]] = {}
    for i, n in enumerate(notes):
        if not n.is_rest:
            bars.setdefault(n.bar, []).append(i)
    return bars


def region_start_keys(*, header: ScoreHeader) -> dict[int, tuple[str, ...]]:
    """bar -> letters cancelled by the key change starting there (T4)."""
    out: dict[int, tuple[str, ...]] = {}
    for prev, region in zip(header.key_regions, header.key_regions[1:]):
        out[region.start_bar] = cancelled_letters(prev.key, region.key)
    return out
