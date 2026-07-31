"""T6 structural scans: the two form signals no earlier layer can supply. Pure + deterministic.

Finding 0191 measured every precomputed structural signal and found each too weak to stand alone,
which is why `classify_form` is occasion-prior. These two scans exist to reach the ambiguous tail
-- the movements with no occasion at all -- and they are read ONLY there, after every occasion
branch, at a confidence that says so.

Neither is expressible from an existing Tier-2 table, which is the whole reason they are new code
rather than another query:

  * `bass_ostinato` -- `tSequenceCand` holds only TRANSPOSED sequences over three intervals
    (`decorate_figures.sequence_candidates` requires `transposition <> 0`), so it cannot see a
    verbatim 4-8 bar ground at all.
  * `bipartite` -- T4's arrest gate is calibrated at 5x the median duration to honour D017's
    "interior cadences are rare", which is exactly what suppresses binary's defining MEDIAL
    cadence (gigue 0%, sarabande 44%). The medial arrest is therefore read HERE at a looser
    multiple, as the finding directs, rather than by re-opening T4's gate for every movement.

The third scan the finding names -- head recurrence for ritornello -- is NOT here. It is the
`ritornello` role T5 already writes (finding 0190), so T6 counts `tTheme` rows instead of
scanning again (A007).

BOTH SCANS ARE WITHHELD RATHER THAN GUESSED for a movement with no bars or no measurable median:
they return False, which `classify_form` reads as "this signal did not fire", never as evidence
against the form. A False here can mean absent OR unmeasurable, and at 0.55 confidence in the
tail branch that conflation is priced in; nothing upstream is allowed to depend on it.
"""
from __future__ import annotations

from corpus.tools.canonical import interpret_cadence_scan
from corpus.tools.canonical.decorate_read import DecoNote

# A ground bass is 3..8 bars stated at least 3 times. Under 3 bars a "period" is a figure and
# every walking bass matches; over 8 it is a section returning, not an ostinato. Three laps is
# what makes it a ground rather than a repeat (finding 0191).
MIN_PERIOD = 3
MAX_PERIOD = 8
MIN_LAPS = 3
# One differing note per lap: a ground is varied at its cadence and is still the same ground.
MAX_DRIFT = 1
# The binary seam sits at the halfway point give or take a tenth of the movement -- wider and
# "medial" stops meaning anything, since any cadence in the middle third would qualify.
MEDIAL_WINDOW = 0.10
# Half T4's 5.0. T4 is deliberately deaf to all but the strongest repose; the medial cadence of a
# binary dance is routinely elided under a running line, which is the case this multiple admits.
MEDIAL_ARREST = 2.5


def scan(notes: list[DecoNote], bass: int | None,
         entries: list[float]) -> tuple[bool, bool]:
    """(bass ostinato, medial bipartition) -- the pair T6 reads, computed from one note list."""
    return bass_ostinato(notes, bass), bipartite(notes, bass, entries)


def bass_ostinato(notes: list[DecoNote], bass: int | None) -> bool:
    """Does the lowest line repeat verbatim on a 3..8 bar period, at least 3 times?

    Compared BAR BY BAR rather than by offset arithmetic: a period stated in bars needs no bar
    length, so nothing has to divide a movement's span by its bar count and inherit the error of
    a partial opening or closing bar. A movement with no bars yields no bars here and is refused.

    THE SEARCH STARTS AT 1, NOT AT MIN_PERIOD, and takes the SMALLEST period that agrees. A
    pattern of period 2 also agrees at 4, 6 and 8, and a held pedal agrees at every period there
    is -- so testing only the 3..8 window would report a one-bar pedal as a three-bar ground and a
    two-bar vamp as a four-bar one. The window is a claim about the TRUE period, so the true
    period is what has to be found first and then measured against it.
    """
    bars = _by_bar([n for n in notes if n.actuator == bass])
    if len(bars) < MIN_PERIOD * MIN_LAPS:
        return False
    order = sorted(bars)
    period = next((p for p in range(1, MAX_PERIOD + 1)
                   if _laps_agree(bars, order[0], order[-1], p)), 0)
    return period >= MIN_PERIOD


def bipartite(notes: list[DecoNote], bass: int | None, entries: list[float]) -> bool:
    """A medial bass arrest at the halfway point WITH the head restated across it.

    Both halves are required. An arrest alone is any long note; a restatement alone is any
    sequence. Together they are the binary seam: the first half closes and the second opens by
    stating the subject again, which is what the near-repeat of the opening window amounts to
    once T5 has already located every restatement of the head.
    """
    if bass is None or len(notes) < 2:
        return False
    med = interpret_cadence_scan.median_duration(notes)
    if med <= 0:
        return False
    lo, hi = min(n.offset for n in notes), max(n.offset for n in notes)
    mid, window = (lo + hi) / 2, (hi - lo) * MEDIAL_WINDOW
    if not any(abs(onset - mid) <= window for onset in entries):
        return False
    return any(n.actuator == bass and n.duration_doubt == 0 and n.duration >= MEDIAL_ARREST * med
               for n in notes if abs(n.offset - mid) <= window)


def _by_bar(notes: list[DecoNote]) -> dict[int, tuple[int, ...]]:
    """Pitches per bar in onset order. A note whose bar the corpus withheld is dropped, so a
    metre-less movement produces an empty map rather than one giant pseudo-bar."""
    out: dict[int, list[int]] = {}
    for note in sorted(notes, key=lambda n: (n.offset, n.midi)):
        if note.bar is not None:
            out.setdefault(note.bar, []).append(note.midi)
    return {bar: tuple(pitches) for bar, pitches in out.items()}


def _laps_agree(bars: dict[int, tuple[int, ...]], lo: int, hi: int, period: int) -> bool:
    """Do at least MIN_LAPS consecutive laps of ``period`` bars state the same pitches?

    The drift budget is CAPPED BELOW THE LAP'S OWN LENGTH, which is not a detail: at period 1
    with one note to the bar, a flat budget of one differing note means every bar "agrees" with
    every other, so a through-composed line would report a true period of 1 and every genuine
    ground would be refused as a pedal. A lap that differs in all its notes is a different lap.
    """
    laps = [_lap(bars, lo, period, k) for k in range((hi - lo + 1) // period)]
    if len(laps) < MIN_LAPS or not laps[0]:
        return False
    budget = min(MAX_DRIFT, len(laps[0]) - 1)
    return all(_drift(laps[0], lap) <= budget for lap in laps[1:])


def _lap(bars: dict[int, tuple[int, ...]], lo: int, period: int, k: int) -> tuple[int, ...]:
    return tuple(p for i in range(period) for p in bars.get(lo + period * k + i, ()))


def _drift(a: tuple[int, ...], b: tuple[int, ...]) -> int:
    """Differing pitches between two laps, counting a length difference as drift too."""
    return sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))
