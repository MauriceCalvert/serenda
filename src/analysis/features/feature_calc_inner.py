"""Inner-voice feature calculators (R3.1, analysis_harness.md move B).

The R3.1 harness pull-forward of `nvoice_readiness.md`: what does Bach's INNER voice
do? `feature_calc.py` and `features.py` characterise only the two OUTER streams (the
highest-mean treble and lowest-mean bass, #0256); every note between them survives only
as `Feat.unnamed_onsets` -- a count with no character. These pure functions measure that
middle, mapped to the make-or-break perceptual target (`nvoice_perceptual_target.md`
sec 1/sec 2):

  * REGISTER SEPARATION (sec 1.1): the inner voice owns a band clear of the outers.
    `register_bands` reports the inner's mean and ambitus and the semitone OVERLAP of its
    realised range with each outer range -- 0 = clean separation, > 0 = the bands cross.
  * RECESSIVE PROMINENCE (sec 1.3): the support recedes by BEHAVING as support, never by a
    label (#0113 refuted) and never by loudness (the harpsichord has none). `running_currency`
    reads the inner's share of the piece's finest motion and its own finest value -- a
    support moves in longer values, so a low share / coarse currency is the recede signal.
  * PRESENCE / TACET (sec 1.2, sec 4.3): an inner voice enters and drops out. `tacet_profile`
    reports its entry and exit bar and the interior bars where it is silent.

This is entry-agnostic (it reads GIVEN streams, never splits one -- voice separation stays
refused). DEFERRED here by the R3.1 scope: inner-voice AR(1) stationarity (a time-series
measure, R3.3's re-mine) and the inner's MATERIAL relation to the subject (needs subject
data, not a per-note feature). All functions are pure over `corpus_reader.Row` lists, in
the style of `feature_calc.py`; every number is a defined measurement with no threshold.
"""
from __future__ import annotations

from analysis.io.corpus_reader import Row

# Whole-note tolerance for "same duration", matching features.py's running-currency test.
_CURRENCY_TOL: float = 1e-4


def inner_notes(vs: dict[str, list[Row]], treble: list[Row], bass: list[Row]) -> list[Row]:
    """Every note in a stream that is NEITHER the treble nor the bass the split chose --
    the inner voice(s), flattened and offset-ordered. Identity comparison against the two
    streams `features._treble_bass` returned single-sources the outer selection, so the
    inner is exactly the complement (a 2-stream window yields [])."""
    middle = [r for s in vs.values() if s is not treble and s is not bass for r in s]
    return sorted(middle, key=lambda r: (r.offset, -r.midi))


def register_bands(
    inner: list[Row], treble: list[Row], bass: list[Row]
) -> tuple[float, int, int, int]:
    """(inner_mean, inner_range, inner_treble_overlap, inner_bass_overlap) -- sec 1.1.

    The overlaps measure whether the bands SEPARATE: `inner_treble_overlap` is how many
    semitones the inner's realised range reaches ABOVE the treble's lowest note, and
    `inner_bass_overlap` how many it reaches BELOW the bass's highest note. Both 0 means the
    three bands stack cleanly; a positive value is a crossing of the realised ranges. Empty
    inner (a 2-stream window) => all zeros; the caller's `inner_streams` flags that."""
    if not inner:
        return (0.0, 0, 0, 0)
    lo = min(r.midi for r in inner)
    hi = max(r.midi for r in inner)
    mean = sum(r.midi for r in inner) / len(inner)
    treble_lo = min((r.midi for r in treble), default=hi)
    bass_hi = max((r.midi for r in bass), default=lo)
    return (round(mean, 2), hi - lo, max(0, hi - treble_lo), max(0, bass_hi - lo))


def running_currency(voice: list[Row], piece_fastest: float) -> tuple[float, float]:
    """(share of `voice`'s onsets at `piece_fastest`, `voice`'s OWN finest duration) -- sec 1.3.

    Share at the PIECE's finest currency is how much the voice takes part in the surface's
    fastest motion: a receding support carries a low share. The own-finest duration is the
    voice's coarsest grain of activity -- a support in longer values reads coarser than the
    lead. Empty voice => (0.0, 0.0); the caller maps 0.0 to the withheld currency name."""
    if not voice:
        return (0.0, 0.0)
    at_fastest = sum(1 for r in voice if abs(r.duration - piece_fastest) < _CURRENCY_TOL)
    return (round(at_fastest / len(voice), 3), min(r.duration for r in voice))


def tacet_profile(voice: list[Row]) -> tuple[int, int, int]:
    """(entry_bar, exit_bar, interior_tacet_bars) -- sec 1.2 / sec 4.3 presence.

    Entry and exit are the first and last bar the voice sounds; interior tacet is the count
    of bars BETWEEN them (inclusive span) carrying no onset -- structural rests, the inner
    voice dropping out and re-entering. Leading and trailing silence is excluded (it is the
    voice's span, not a rest within it). Empty voice => (0, 0, 0)."""
    if not voice:
        return (0, 0, 0)
    present = {r.bar for r in voice}
    entry = min(present)
    exit_bar = max(present)
    interior_tacet = sum(1 for b in range(entry, exit_bar + 1) if b not in present)
    return (entry, exit_bar, interior_tacet)
