"""The duetto's certified-interval exchange candidate selection (bicinium_genre.md Device B),
split out of render_certified_exchange under the M008 size law.

Per ranked exchange candidate, PREFER the CS lifted a genuine 10th/12th above the subject (the
certified interval EXHIBITION) when scheduled and it seats clean; else fall to the generic own-octave
swap. Both then go through the identical context acceptance gate in the caller. The lift itself is
computed once, by the ranking (`counterpoint.episode_exchange.rank_seated`, which carries it on each
`SeatedExchange` because it prices the beat octaves of the pair it will seat, W4); this only orders
the two options."""
from __future__ import annotations

from counterpoint.certify_slice import SliceVoice


def exchange_cs_options(*, lifted: SliceVoice | None, cs: SliceVoice) -> list[SliceVoice]:
    """The CS candidates to seat this exchange rep with, best first: the certified interval lift
    (*lifted*, present when an interval is scheduled and it seats clean) then the generic own-octave
    swap. For every non-duetto genre no interval is scheduled, *lifted* is None, and only the generic
    CS is returned (byte-identical)."""
    return [cs] if lifted is None else [lifted, cs]
