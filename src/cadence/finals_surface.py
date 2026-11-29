"""Does a Bach final keep the piece's running SURFACE? (the running-final draw's surface filter)

A running piece closes on a real Bach final (operator ruling 2026-08-21) that must not rupture its
texture: after bars of running 16ths, a chorale's half-note close is a different piece. The filter
asks the two corpus questions that ruling is about, both in `common.currency` classes:

  * BODY  -- did Bach write this close for a body running in the piece's currency? A close taken
             from a chorale, an aria or a tutti (an 8th body) is out; so is one from a 32nd
             capriccio, whose run into the cadence belongs to a faster piece. A property of the
             SOURCE movement, stored by the miner (`body_currency`) and read with the other stored
             descriptors (`closes_a_matching_body`).
  * CLOSE -- do the lines the piece will actually STAMP still run at least that fast
             (`keeps_running`)? Judged on the drawn lines, never on Bach's whole window: a
             chorale prelude runs 16ths in its inner voices while the soprano and bass a two-voice
             piece keeps move in quarters, and it is those two the ear hears. A written-out 32nd
             turn into the cadence is still running; one held chord, or quarter-note homophony, is
             the rupture itself.

What it deliberately does NOT ask is how slow the window's median note is. The arrival is held --
that is what landing means (`cadence_retrieval._lands`) -- so the median folds the held tonic into
the motion. Over the vocabulary, 209 finals close a 16th body; the median of 86 of them is an 8th
and 135 sit above the former ceiling (1.5x the surface, 3/32) -- Bach's ordinary broadened close,
refused. It refused all nine minor 2/4 finals, which is what crashed a minor 2/4 prelude (Em, seed
34). Measured on `data/cadences/bach_finals.json` (`body_currency` mined by
tools/research/extract_bach_finals.py) and on the drawn lines (2026-09-17: 18 of the finals the body test
admits at a 16th surface stamp lines moving only in 8ths or slower, which `keeps_running` refuses).
"""
from fractions import Fraction

from common.currency import CURRENCY_NAMES, currency_class, currency_of, faster


def closes_a_matching_body(entry: dict, *, subdivision: Fraction) -> bool:
    """True when `entry` closes a movement body written in the piece's running currency.
    `subdivision` is the piece's running note value (1/16 for a 16th surface). Defensive over the
    vocabulary file: an entry carrying no measured body is a stale mine, and throws with the fix."""
    assert "body_currency" in entry and entry["body_currency"] in (None, *CURRENCY_NAMES), (
        f"Bach final movement {entry.get('movement_id')!r} carries no measured body surface "
        f"(body_currency={entry.get('body_currency', '<absent>')!r}); the vocabulary predates the "
        f"surface mine -- rebuild it with tools/research/extract_bach_finals.py")
    return entry["body_currency"] == currency_of(float(subdivision))


def keeps_running(lines: tuple, *, subdivision: Fraction) -> bool:
    """True when the lines to be STAMPED -- every note of every drawn (onset, dur, midi) line --
    run in a currency at least as fast as the piece's running note value."""
    stamped: list[float] = [float(dur) for line in lines for _onset, dur, _midi in line]
    return not faster(currency_of(float(subdivision)), currency_class(stamped))
