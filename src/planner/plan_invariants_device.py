"""The duetto device spec-invariants (bicinium_genre.md S3.4), split out of plan_invariants under
the M008 size law. These runtime checks are the authority (the Alloy model once mirrored here was
archived 2026-09-15).

StrettoIffDelay (widened for the mirror stretto) + MirrorStrettoIffOffset bind a delay-bearing
entry to exactly the two grail device treatments; ExchangeIffShift binds an episode's scheduled
voice exchange to a certified double-counterpoint interval. All vacuously true on a non-duetto plan.
"""
from common.domain import EntrySpec, EpisodeSpec, GRAIL_DEVICE_TREATMENTS

# The certified double-counterpoint interval NUMBERS a duetto exchange may exhibit (octave, tenth,
# twelfth -- the values `invertible_at` carries).
_DCP_INTERVAL_NUMBERS: frozenset[int] = frozenset({8, 10, 12})


def validate_device_specs(
    entries: list[EntrySpec], episodes: list[EpisodeSpec],
) -> None:
    """Raise ValueError on a violated device invariant (bicinium_genre.md S3.4)."""
    # A DELAY-bearing treatment iff a delay -- StrettoIffDelay widened to admit the mirror stretto
    # (StrettoIffDelay + MirrorStrettoIffOffset): the two grail device treatments (stretto,
    # mirror_stretto) are exactly the entries that carry a delay; every other treatment states its
    # line whole. Vacuously true on any non-duetto plan (no mirror_stretto entry).
    for e in entries:
        if (e.treatment in GRAIL_DEVICE_TREATMENTS) != (e.delay is not None):
            raise ValueError(
                f"Entry at bar {e.bar}: treatment {e.treatment!r} with "
                f"delay {e.delay!r} (invariantStrettoIffDelay / MirrorStrettoIffOffset): "
                f"a stretto/mirror_stretto entry MUST carry a delay, and no other treatment may"
            )

    # ExchangeIffShift: an episode that schedules a certified voice EXCHANGE names a real
    # double-counterpoint interval (8/10/12) AND fires the exchange (exchange_at is set); the
    # interval is certified by construction (deploy_exchange INTERSECT pair.invertible_at). Vacuously
    # true on every non-duetto plan (exchange_interval is None).
    for ep in episodes:
        if ep.exchange_interval is None:
            continue
        if ep.exchange_interval not in _DCP_INTERVAL_NUMBERS:
            raise ValueError(
                f"Episode at bar {ep.start_bar}: exchange_interval {ep.exchange_interval!r} is not a "
                f"certified double-counterpoint interval {sorted(_DCP_INTERVAL_NUMBERS)} "
                f"(invariantExchangeIffShift)"
            )
        if ep.exchange_at is None:
            raise ValueError(
                f"Episode at bar {ep.start_bar}: exchange_interval {ep.exchange_interval} is "
                f"scheduled but exchange_at is None -- an interval exhibition needs the exchange to "
                f"fire (invariantExchangeIffShift)"
            )
