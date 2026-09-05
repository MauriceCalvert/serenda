# Duration convention: whole-note units.

# lawcheck: M008 an analysis/reporting module -- a flat list of independent, single-purpose
# statistics, one function per measurement, read as a whole beside the report they build.

"""The canon's own MEASUREMENTS (design section 11.7/11.9, finding #0349) -- the statistics the
canon has been judged by, as committed code instead of a session's scratch script.

Two families, both falsifiable and both calibrated against `canonical.db` (design section 2.1,
measured 2026-09-04 over the nine Goldberg canons and the four Art of Fugue canons):

  * REPETITION of one composed line -- the non-periodic quasi-repeat coverage the shipped
    `checker.repetition` gate cannot express (it scans consecutive strict-period runs only, which
    is the blind spot section 11.7 names). Bach's canon leaders read 0-6% coverage over the Art of
    Fugue canons and 25% over Goldberg 27; the engine's dux read 85.1% before the span schedule.
  * HARMONIC CONTENT of the strict pair -- distinct pitch classes per metrical window, and the
    non-chord-tone fraction against the best-fitting triad of that window, split on-beat/off-beat.
    This is where the corpus contradicts the per-BAR reading: Bach's accompanied pairs sound all
    seven degrees in 39.7% of bars (up to 92.9% in Goldberg 3), so a bar count near that is normal;
    what separates him is the BEAT -- 82-94% of his pair's on-beat notes are chord tones of a
    single triad (on-beat NCT 0.18, off-beat 0.42).

Pure: every function takes note rows and returns numbers. The `.note` reader and the printing live
in `tools/canon_measure.py` (A010).
"""

from collections import Counter
from fractions import Fraction

from checker.note_stream_reader import NoteRow
from theory.grid_harmony import triad_pcs
from theory.harmony_infer import triad_scores
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

_OCTAVE: int = 12
# The figure width the corpus separation was measured at (design section 11.7): eight consecutive
# (pitch, duration) events. Shorter windows match by accident in any tonal line; longer ones stop
# matching at all in real Bach.
FIGURE_NOTES: int = 8
# The width the SEQUENCE question is asked at, which is NOT the same width (design 11.11). A
# Fortspinnung sequence re-states one CELL a step on, and a cell is four or five notes; an
# eight-note window straddles the cell seam, so it can never match a sequenced cell and reads 0
# whatever the line does. Sections 11.7/11.8 measured "shapes at more than one pitch level, still
# 0" at the figure width and drew that conclusion from the window, not from the music.
CELL_NOTES: tuple[int, ...] = (4, 5)
# The candidate set is the seven DIATONIC triads of the window's key, and the scoring is
# `theory.harmony_infer` -- the same reader the inferred harmonic grid is built with, so the number
# a run prints and the plan the piece was composed against read chords identically (L017).
# It used to be all twelve roots by three qualities, which admits a chord on every chromatic root
# and so could explain a rub as harmony; that reading is gone.


def _grams(rows: tuple[NoteRow, ...], width: int) -> list[tuple[tuple[int, Fraction], ...]]:
    """Every `width`-event (pitch, duration) window of one voice, in order."""
    events = [(r.midi, r.duration) for r in rows]
    return [tuple(events[i:i + width]) for i in range(len(events) - width + 1)]


def figure_coverage(rows: tuple[NoteRow, ...], width: int = FIGURE_NOTES) -> float:
    """The share of a voice's notes that lie inside SOME `width`-note figure occurring more than
    once ANYWHERE in that voice -- non-periodic and non-consecutive, which is what separates a
    rut from a line and what `checker.repetition` (strict consecutive periods) cannot see."""
    grams = _grams(rows, width)
    if not grams:
        return 0.0
    counts = Counter(grams)
    covered: set[int] = set()
    for i, g in enumerate(grams):
        if counts[g] > 1:
            covered.update(range(i, i + width))
    return len(covered) / len(rows)


def longest_self_repeat(rows: tuple[NoteRow, ...]) -> int:
    """The longest run of consecutive (pitch, duration) events occurring at least twice in the
    voice -- the verbatim self-quotation length. Real Bach leaders: 1-12 notes."""
    events = [(r.midi, r.duration) for r in rows]
    best: int = 0
    for width in range(FIGURE_NOTES, len(events) + 1):
        if max(Counter(_grams(rows, width)).values(), default=0) < 2:
            break
        best = width
    return best


def figure_recurrence(rows: tuple[NoteRow, ...], width: int = FIGURE_NOTES) -> tuple[int, int]:
    """`(distinct repeated figures, the most-repeated one's count)`. Bach: a handful, 2-3x."""
    counts = Counter(_grams(rows, width))
    repeated = [n for n in counts.values() if n > 1]
    return len(repeated), max(repeated, default=0)


def sequenced_shapes(rows: tuple[NoteRow, ...], width: int = FIGURE_NOTES) -> int:
    """How many recurring SHAPES (interval + duration, transposition-invariant) sound at more than
    one pitch level -- Fortspinnung, the thing that separates a sequence from a restatement. Bach's
    recurring shapes arrive at 2-3 levels; a line whose shapes all sit at ONE level restates but
    never sequences (design section 8, finding #0349)."""
    events = [(r.midi, r.duration) for r in rows]
    levels: dict[tuple, set[int]] = {}
    for i in range(len(events) - width + 1):
        window = events[i:i + width]
        shape = tuple((window[k + 1][0] - window[k][0], window[k][1]) for k in range(width - 1))
        levels.setdefault(shape, set()).add(window[0][0])
    return sum(1 for seen in levels.values() if len(seen) > 1)


def windows(rows: tuple[NoteRow, ...], unit: Fraction, end: Fraction) -> list[list[NoteRow]]:
    """The voice rows bucketed by ONSET into half-open windows of `unit` over `[0, end)`."""
    count: int = int(end / unit)
    out: list[list[NoteRow]] = [[] for _ in range(count)]
    for r in rows:
        idx: int = int(r.onset / unit)
        if 0 <= idx < count:
            out[idx].append(r)
    return out


def best_triad(pcs: list[int], key: str) -> frozenset[int]:
    """The DIATONIC triad of `key` explaining the most of `pcs`, ties to the lowest root degree. A
    window with no note has no chord, so the caller skips it."""
    assert pcs, "best_triad needs at least one pitch class -- an empty window implies no chord"
    counted: Counter = Counter(pcs)
    weights = {pc: Fraction(n) for pc, n in counted.items()}
    scores = triad_scores(weights=weights, key=key)
    best = max(scores.values())
    return triad_pcs(key=key, root_degree=min(d for d, v in scores.items() if v == best))


def nct_split(
    *, buckets: list[list[NoteRow]], unit: Fraction, beat: Fraction, key: str,
) -> tuple[float, float, float]:
    """`(all, on-beat, off-beat)` non-chord-tone fractions over the windows -- each window fitted
    with its own best DIATONIC triad of `key`, each note scored against it, and split on whether the
    note attacks on a `beat` multiple. Bach's pair, at the beat unit: 0.30 / 0.18 / 0.42."""
    tallies: dict[str, list[int]] = {"all": [0, 0], "on": [0, 0], "off": [0, 0]}
    for bucket in buckets:
        if not bucket:
            continue
        triad = best_triad([r.midi % _OCTAVE for r in bucket], key)
        for r in bucket:
            off_chord: int = 0 if r.midi % _OCTAVE in triad else 1
            on_beat: str = "on" if r.onset % beat == 0 else "off"
            # NOT `key`: that names the musical key this window's triad is read in, and rebinding it
            # here made the next bucket ask for the triads of "off".
            for tally in ("all", on_beat):
                tallies[tally][0] += off_chord
                tallies[tally][1] += 1
    return tuple(t[0] / t[1] if t[1] else 0.0 for t in tallies.values())  # type: ignore[return-value]


def saturation(buckets: list[list[NoteRow]]) -> tuple[float, float]:
    """`(mean distinct pitch classes per sounding window, share of windows sounding all seven)`."""
    sizes = [len({r.midi % _OCTAVE for r in b}) for b in buckets if b]
    if not sizes:
        return 0.0, 0.0
    return sum(sizes) / len(sizes), sum(1 for n in sizes if n >= 7) / len(sizes)


def chromatic_per_window(buckets: list[list[NoteRow]], key: str) -> float:
    """Mean count of distinct pitch classes per sounding window that lie OUTSIDE the natural scale
    of `key` -- the accidental content. Bach's canonic pairs: 0.12-2.07 per bar. A line with none
    has not travelled (finding #0349)."""
    root_pc, mode = parse_key(key=key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    natural = frozenset((root_pc + s) % _OCTAVE for s in scale)
    counts = [len({r.midi % _OCTAVE for r in b} - natural) for b in buckets if b]
    return sum(counts) / len(counts) if counts else 0.0


def struck_compound_seconds(a: tuple[NoteRow, ...], b: tuple[NoteRow, ...]) -> int:
    """Notes of `a` and `b` attacking TOGETHER a compound second apart (9th, 16th, ...) -- the
    struck ninth the cadence-scoped `unprepared_dissonance` never sees (finding #0349, Bob)."""
    onsets: dict[Fraction, list[int]] = {}
    for r in a:
        onsets.setdefault(r.onset, []).append(r.midi)
    hits: int = 0
    for r in b:
        for other in onsets.get(r.onset, []):
            gap: int = abs(r.midi - other)
            hits += 1 if gap > _OCTAVE and gap % _OCTAVE in (1, 2) else 0
    return hits
