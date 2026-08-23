"""The duetto's certified-interval exchange candidate selection (bicinium_genre.md Device B),
split out of render_certified_exchange under the M008 size law.

Per ranked exchange candidate, PREFER the CS lifted a genuine 10th/12th above the subject (the
certified interval EXHIBITION) when scheduled and it seats clean; else fall to the generic own-octave
swap. Both then go through the identical context acceptance gate in the caller."""
from __future__ import annotations

from counterpoint.certify_slice import SliceVoice
from counterpoint.episode_exchange import seated_at_interval


def exchange_cs_options(
    *, interval: int | None, subject: SliceVoice, cs: SliceVoice,
    key: str, metre: tuple[int, int], ranges: dict[int, tuple[int, int]],
) -> list[SliceVoice]:
    """The CS candidates to seat this exchange rep with, best first: the certified interval lift
    (when scheduled and it seats clean) then the generic own-octave swap. For every non-duetto genre
    *interval* is None, so only the generic CS is returned (byte-identical)."""
    options: list[SliceVoice] = []
    if interval is not None:
        lifted: SliceVoice | None = seated_at_interval(subject, cs, interval, key, metre, ranges)
        if lifted is not None:
            options.append(lifted)
    options.append(cs)
    return options
