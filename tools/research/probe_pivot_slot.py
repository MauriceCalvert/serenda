"""How much of an elided-pivot half-bar states the chord the pivot exists to sound? (#0439 class 2)

    .venv/Scripts/python.exe tools/research/probe_pivot_slot.py --db <canonical.db> --slice inventions \
        [--compose invention:C:1336 invention:F:1168 ...]

#0439 class 2 measured that three of six of our pivot half-bars sound 40-55% of their notes
OUTSIDE the applied-dominant triad the seam stamps there, and recorded that the number HAS NO
TARGET: in a running-sixteenth texture a large share of non-chord tones is ordinary passing
motion, and nothing said what share Bach's own pivot half-bars carry. This measures both sides
with ONE instrument so the two numbers are comparable.

The slot, on both sides, is the chord `harmonic_planner_seam._apply_seam_applied_dominant_imitative`
stamps: the DOMINANT TRIAD OF THE INCOMING KEY (`theory.grid_harmony.dominant_triad_pcs`), over the
SECOND HALF-BAR of the last outgoing bar. Corpus seams come from `tKeyArea` (the corpus's own
key-area reading, the same table `mine_invention_journey.py` reads); composed pivots are read from
`result.plan.harmonic_grid` -- the SLOT is the authority, never the trace prose.

Three statistics per half-bar, each stated n/n:

  * `out_all`    notes whose pitch class is outside the slot chord, over all notes sounding in
                 the half-bar. This is #0439's own 40-55% statistic.
  * `out_beats`  the same, restricted to notes ON a beat onset -- where a stated harmony has to
                 be if it is stated at all. #0439's heard passage sounded the chord only on weak
                 sixteenths, so this is the statistic that separates "passing motion" from "the
                 chord is not there".
  * `lt`         whether the INCOMING key's raised leading tone sounds in the half-bar at all --
                 the elided pivot's one chromatic signature, present or absent, no share.

and one CONTROL per seam: the same three over the second half-bars of every OTHER bar of the
outgoing key area, against the SAME chord. A seam half-bar that is no lower than the control is
not stating the pivot; a corpus whose control is as low as its seam has no pivot to measure.

POPULATION: only metres with a real half-bar (`theory.metre.has_half_bar`) are measured -- a
triple bar's midpoint falls inside a beat, so the slot this probe measures cannot exist there.
Excluded movements are named, never dropped silently. `invention.yaml` fixes 4/4, so the
composed side is always in the measured population.

Mechanical only: it reports what sounds against a planned chord, never whether that is wanted.
"""
# lawcheck: M008 a measurement script, one function per statistic, over the module cap by design:
# both sides of the comparison must be computed by the SAME code or the two numbers are not
# comparable, which is the whole point of the instrument. Every function stays inside the
# 30-statement function cap on its own terms -- the reading half and the printing half of the
# corpus report are separate functions, not one long one hidden behind this marker.
from __future__ import annotations

import sqlite3
import sys
from collections import Counter
from pathlib import Path

from analysis.harmony.journey_mine import parse_key as parse_corpus_key, roman
from analysis.io.mined_slice import slice_movements, work_sort_key
from analysis.io.tool_args import required_flag
from common.constants import PITCH_CLASS_NAMES
from common.domain_harmony import HarmonicSlot
from common.domain_note import Note
from driver import compose
from theory.chord_spelling import quality_pcs
from theory.grid_harmony import dominant_triad_pcs
from theory.metre import bar_and_beat, has_half_bar

_USAGE: str = (
    "python tools/research/probe_pivot_slot.py --db <canonical.db> --slice <name> "
    "[--compose <genre>:<key>:<seed> ...]")

# A key-area row's own spelling ("A# major") -> the internal convention ("A#", "Am").
_MINOR_SUFFIX: str = "m"
_PC_NAMES: tuple[str, ...] = PITCH_CLASS_NAMES
# The leading tone of a key, in semitones above its tonic: the pivot's one chromatic note.
_LEADING_TONE: int = 11
# A SETTLED seam: both key areas last at least this many bars. `tKeyArea` segments a passing
# tonicisation as its own one-bar area, and a one-bar area's boundary is not the kind of arrival
# our journey plans, so the pooled numbers are reported again over this subset.
_SETTLED_DWELL_BARS: int = 2

# One half-bar's measurement: (outside, total, outside on beats, on beats, leading tone sounds).
# The last field is None where no incoming key defines a leading tone -- the FLOOR baseline
# measures a half-bar against the chord already sounding in it, and there is no pivot to look for.
_Row = tuple[int, int, int, int, bool | None]
# One corpus seam: its half-bar row, the shorter of the two areas' dwells in bars, and the
# degree (in the INCOMING key) of the last chord of the approach.
_Seam = tuple[_Row, int, str]


def _internal_key(*, corpus_key: str) -> str:
    """`"A# major"` -> `"A#"`, `"E minor"` -> `"Em"` (vocabulary.md: uppercase root = major)."""
    pc, mode = parse_corpus_key(key=corpus_key)
    return _PC_NAMES[pc] + (_MINOR_SUFFIX if mode == "minor" else "")


def _shares(*, pcs: list[int], beat_pcs: list[int], chord: frozenset[int],
            tonic_pc: int | None) -> _Row:
    """(outside, total, outside on beats, on beats, the incoming leading tone sounds).

    `tonic_pc` is the INCOMING key's tonic; None where the measurement has no incoming key, and
    the leading-tone field is then None rather than a default False that would read as absence."""
    return (
        sum(1 for pc in pcs if pc not in chord), len(pcs),
        sum(1 for pc in beat_pcs if pc not in chord), len(beat_pcs),
        None if tonic_pc is None
        else (tonic_pc + _LEADING_TONE) % 12 in pcs,  # lawcheck: L028 pitch-class wrap -- a coordinate fold
    )


def _pooled(rows: list[_Row]) -> str:
    """The pooled line for a set of half-bars: both shares n/n, and the leading-tone count."""
    if not rows:
        return "no half-bar measured"
    out = sum(r[0] for r in rows)
    total = sum(r[1] for r in rows)
    beat_out = sum(r[2] for r in rows)
    beats = sum(r[3] for r in rows)
    defined = [r for r in rows if r[4] is not None]
    beat_share = f"{beat_out / beats:.2f}" if beats else "null (no note on a beat)"
    lt = (f"{sum(1 for r in defined if r[4]):3}/{len(defined)}" if defined
          else "not defined (no incoming key)")
    return (f"{len(rows):3} half-bars   out_all {out:4}/{total:<4} {out / total:.2f}   "
            f"out_beats {beat_out:3}/{beats:<3} {beat_share}   "
            f"leading tone sounds {lt}")


# ---------------------------------------------------------------- the corpus side


def _corpus_areas(conn: sqlite3.Connection, movement: int) -> list[tuple[int, int, str]]:
    """`tKeyArea` rows in bar order, consecutive equal keys COLLAPSED (journey_mine's rule:
    the shape of a journey is its sequence of CHANGES, not of segments)."""
    out: list[tuple[int, int, str]] = []
    for bar_lo, bar_hi, key in conn.execute(
            "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement=? ORDER BY bar_lo",
            (movement,)):
        if out and out[-1][2] == key:
            out[-1] = (out[-1][0], bar_hi, key)
            continue
        out.append((bar_lo, bar_hi, key))
    return out


def _corpus_half_bar(conn: sqlite3.Connection, movement: int, bar: int,
                     time_num: int) -> tuple[list[int], list[int]]:
    """(pitch classes sounding in the bar's SECOND HALF, those on a beat onset). `beat` is
    1-based in the metre's own unit, so the second half opens at `1 + time_num / 2`."""
    half: float = 1.0 + time_num / 2
    pcs: list[int] = []
    beat_pcs: list[int] = []
    for midi, beat in conn.execute(
            "SELECT midiNote, beat FROM vNoteStrict WHERE movement=? AND bar=? AND beat>=? "
            "AND junk_reason IS NULL ORDER BY beat", (movement, bar, half)):
        pcs.append(midi % 12)  # lawcheck: L028 pitch-class wrap -- a coordinate fold
        if beat == int(beat):
            beat_pcs.append(midi % 12)  # lawcheck: L028 pitch-class wrap -- a coordinate fold
    return pcs, beat_pcs


def _bar_window(conn: sqlite3.Connection, movement: int, bar: int,
                metre: tuple[int, int]) -> tuple[float, float] | None:
    """(bar start, bar end) in whole notes, derived from a note's OWN `Offset` and `beat`, so a
    movement whose bar 1 does not open at zero is still windowed correctly. None when the bar
    holds no note at all -- a window cannot be derived from nothing and is never assumed."""
    row = conn.execute(
        "SELECT Offset, beat FROM vNoteStrict WHERE movement=? AND bar=? AND junk_reason IS NULL "
        "ORDER BY Offset LIMIT 1", (movement, bar)).fetchone()
    if row is None:
        return None
    beat_unit: float = 1.0 / metre[1]  # lawcheck: L028 whole notes per beat -- the metre's denominator IS that conversion
    # lawcheck: L028 `beat` is 1-based, so (beat - 1) beats times whole-notes-per-beat is the
    # note's distance from its bar's start IN WHOLE NOTES -- a unit conversion, then a subtraction
    # within one unit. Same for the bar's own length, `time_num` beats in whole notes.
    start: float = row[0] - (row[1] - 1.0) * beat_unit
    return start, start + metre[0] * beat_unit


def _seam_degrees(conn: sqlite3.Connection, movement: int, bar: int, metre: tuple[int, int],
                  incoming: str) -> list[str]:
    """The degree IN THE INCOMING KEY of every `tHarmony` chord sounding in the bar's second half,
    in onset order. This is the corpus's OWN harmonic reading of the approach, not a triad this
    probe imposed on it: if Bach voices the seam as an applied dominant, the last of these is V."""
    window = _bar_window(conn, movement, bar, metre)
    if window is None:
        return []
    start, end = window
    mid: float = (start + end) / 2
    tonic_pc, mode = parse_corpus_key(key=incoming)
    return [roman(root_pc=root, tonic_pc=tonic_pc, tonic_mode=mode, token_mode="major")
            for root, in conn.execute(
                "SELECT root_pc FROM tHarmony WHERE movement=? AND onset+span>? AND onset<? "
                "ORDER BY onset", (movement, mid, end))]


def _corpus_seams(conn: sqlite3.Connection, movement: int, metre: tuple[int, int],
                  ) -> tuple[list[_Seam], list[_Row], list[_Seam]]:
    """(seam records, control half-bars, the bar BEFORE each seam) for one movement, each measured
    against the applied dominant of its own seam's INCOMING key. The control is every other bar of
    the same outgoing area -- the same chord, a bar that is not the approach.

    The third list exists to refuse ONE confound, and only that: a key-area detector needs evidence
    of the new key before it will declare it, so a boundary can fall a bar LATE and the real
    approach be `bar_hi - 1`. If the approach is voiced as the incoming dominant at all, the shift
    is where it shows. Measured, not assumed away."""
    areas = _corpus_areas(conn, movement)
    seams: list[_Seam] = []
    controls: list[_Row] = []
    prior: list[_Seam] = []
    for (lo, hi, _outgoing), (nlo, nhi, incoming) in zip(areas, areas[1:]):
        tonic_pc: int = parse_corpus_key(key=incoming)[0]
        chord: frozenset[int] = dominant_triad_pcs(key=_internal_key(corpus_key=incoming))
        dwell: int = min(hi - lo + 1, nhi - nlo + 1)
        for bar in range(lo, hi + 1):
            pcs, beat_pcs = _corpus_half_bar(conn, movement, bar, metre[0])
            if not pcs:
                continue
            row = _shares(pcs=pcs, beat_pcs=beat_pcs, chord=chord, tonic_pc=tonic_pc)
            degrees = _seam_degrees(conn, movement, bar, metre, incoming)
            record: _Seam = (row, dwell, degrees[-1] if degrees else "none")
            if bar == hi:
                seams.append(record)
                continue
            controls.append(row)
            if bar == hi - 1:
                prior.append(record)
    return seams, controls, prior


def _corpus_floor(conn: sqlite3.Connection, movement: int, metre: tuple[int, int]) -> list[_Row]:
    """Every second half-bar against the chord the corpus's OWN analysis puts at its opening
    instant. This is our planner's operation -- ONE chord asked to describe ONE half-bar --
    performed on Bach with Bach's own chord, so it is the FLOOR: the share of a half-bar of this
    texture that no single chord can account for, whatever chord is chosen."""
    rows: list[_Row] = []
    for bar, in conn.execute(
            "SELECT DISTINCT bar FROM vNoteStrict WHERE movement=? AND junk_reason IS NULL "
            "ORDER BY bar", (movement,)):
        window = _bar_window(conn, movement, bar, metre)
        pcs, beat_pcs = _corpus_half_bar(conn, movement, bar, metre[0])
        if window is None or not pcs:
            continue
        chord_row = conn.execute(
            "SELECT root_pc, quality FROM tHarmony WHERE movement=? AND onset<=? AND onset+span>? "
            "ORDER BY onset LIMIT 1", (movement, (window[0] + window[1]) / 2,
                                       (window[0] + window[1]) / 2)).fetchone()
        if chord_row is None:
            continue
        rows.append(_shares(pcs=pcs, beat_pcs=beat_pcs, tonic_pc=None,
                            chord=quality_pcs(root_pc=chord_row[0], quality=chord_row[1])))
    return rows


def _threshold_census(rows: list[_Row], threshold: float) -> str:
    """How many half-bars would a rule "fault a pivot slot stated by less than `threshold` of its
    own notes" reject? Asked of the CORPUS, this is the rule's false-rejection rate on Bach."""
    over: int = sum(1 for r in rows if r[1] and r[0] / r[1] >= threshold)
    return f"out_all >= {threshold:.2f}: {over}/{len(rows)}"


def _degree_census(seams: list[_Seam]) -> str:
    """How the corpus's own analysis reads the chord that ENDS each approach, as a degree of the
    incoming key. `V` is the elided pivot our planner stamps; anything else is not one."""
    counts = Counter(degree for _row, _dwell, degree in seams)
    total: int = len(seams)
    top = ", ".join(f"{glyph}={n}/{total}" for glyph, n in counts.most_common(6))
    return f"last chord of the approach, as a degree of the INCOMING key: {top}"


def corpus_measure(*, db: Path, slice_name: str) -> tuple[list[_Seam], list[_Row], list[_Row],
                                                          list[_Seam], list[str], int]:
    """(seams, controls, floor, one-bar-earlier seams, the movements excluded by metre, the size
    of the slice), pooled over the slice. Printing is the caller's job -- this only reads. The
    slice size travels with the exclusions so the report can state them n/n."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    pooled: list[_Seam] = []
    pooled_control: list[_Row] = []
    pooled_floor: list[_Row] = []
    pooled_prior: list[_Seam] = []
    skipped: list[str] = []
    for movement, work in sorted(works.items(), key=lambda kv: work_sort_key(kv[1])):
        metre: tuple[int, int] = conn.execute(
            "SELECT time_num, time_den FROM vMovement WHERE ID=?", (movement,)).fetchone()
        if not has_half_bar(metre=metre):
            skipped.append(f"{work} ({metre[0]}/{metre[1]})")
            continue
        seams, controls, prior = _corpus_seams(conn, movement, metre)
        pooled.extend(seams)
        pooled_control.extend(controls)
        pooled_prior.extend(prior)
        pooled_floor.extend(_corpus_floor(conn, movement, metre))
        print(f"  {work} {metre[0]}/{metre[1]}  seam  {_pooled([s[0] for s in seams])}")
    conn.close()
    assert pooled, f"slice {slice_name!r} yielded no interior key seam in a metre with a half-bar"
    return pooled, pooled_control, pooled_floor, pooled_prior, skipped, len(works)


def corpus_report(*, db: Path, slice_name: str) -> list[_Seam]:
    """Measure every interior key seam of the slice; print per work, return the pooled seams."""
    pooled, pooled_control, pooled_floor, pooled_prior, skipped, n_works = corpus_measure(
        db=db, slice_name=slice_name)
    settled: list[_Seam] = [s for s in pooled if s[1] >= _SETTLED_DWELL_BARS]
    print(f"\n  CORPUS seam half-bars     {_pooled([s[0] for s in pooled])}")
    print(f"  CORPUS control half-bars  {_pooled(pooled_control)}")
    print(f"  CORPUS floor (own chord)  {_pooled(pooled_floor)}")
    print(f"  CORPUS one bar EARLIER    {_pooled([s[0] for s in pooled_prior])}")
    print(f"  CORPUS settled seams only ({_SETTLED_DWELL_BARS}+ bars each side) "
          f"{_pooled([s[0] for s in settled])}")
    print(f"  {_degree_census(pooled)}")
    print(f"  settled only: {_degree_census(settled)}")
    print(f"  one bar earlier: {_degree_census(pooled_prior)}")
    rows: list[_Row] = [s[0] for s in pooled]
    print(f"  a share rule's cost on Bach's own seams -- "
          f"{_threshold_census(rows, 0.40)}, {_threshold_census(rows, 0.55)}")
    print(f"  excluded, no half-bar in the metre ({len(skipped)} of {n_works}): "
          f"{', '.join(skipped)}")
    return pooled


# ---------------------------------------------------------------- the composed side


def _pivot_slots(slots: tuple[HarmonicSlot, ...]) -> list[HarmonicSlot]:
    """The elided-pivot slots: a `V/x` slot whose successor opens a DIFFERENT local key. The key
    change is what makes it a seam rather than any other applied dominant."""
    return [a for a, b in zip(slots, slots[1:])
            if a.numeral.startswith("V/") and b.local_key != a.local_key]


def _composed_half_bar(*, notes: list[Note], slot: HarmonicSlot,
                       metre: tuple[int, int]) -> tuple[list[int], list[int]]:
    """(pitch classes sounding inside the slot, those on a beat onset)."""
    inside = sorted((n for n in notes if slot.start <= n.onset < slot.end), key=lambda n: n.onset)
    pcs: list[int] = [n.pitch % 12 for n in inside]  # lawcheck: L028 pitch-class wrap -- a coordinate fold
    beat_pcs: list[int] = [n.pitch % 12 for n in inside  # lawcheck: L028 pitch-class wrap -- a coordinate fold
                           if bar_and_beat(onset=n.onset, metre=metre)[1].denominator == 1]
    return pcs, beat_pcs


def _piece_rows(*, spec: str) -> tuple[list[_Row], list[_Row]]:
    """(the piece's pivot slots, ALL its planned slots), each measured against its OWN chord.

    The second list is this output's own baseline: a pivot's share means nothing until an
    ordinary slot's share is on the page beside it."""
    genre, home_key, seed = spec.split(":")
    result = compose({"genre": genre, "home_key": home_key, "seed": int(seed)},
                     output_dir=None, trace=False, humanise_profile=None)
    assert result.brief is not None, f"{spec}: compose returned no resolved brief"
    metre: tuple[int, int] = result.brief.metre
    assert has_half_bar(metre=metre), (
        f"{spec} is in {metre[0]}/{metre[1]}, whose bar has no half -- the elided pivot "
        f"slot this probe measures cannot exist there")
    pivots: list[HarmonicSlot] = _pivot_slots(result.plan.harmonic_grid.slots)
    rows: list[_Row] = []
    every: list[_Row] = []
    for slot in result.plan.harmonic_grid.slots:
        pcs, beat_pcs = _composed_half_bar(notes=result.notes, slot=slot, metre=metre)
        if not pcs:
            continue
        # An ordinary slot has no incoming key, so its leading-tone field stays undefined.
        every.append(_shares(pcs=pcs, beat_pcs=beat_pcs, chord=slot.chord_pcs, tonic_pc=None))
        if slot not in pivots:
            continue
        row = _shares(pcs=pcs, beat_pcs=beat_pcs, chord=slot.chord_pcs,
                      tonic_pc=(slot.root_pc + 5) % 12)  # lawcheck: L028 pitch-class wrap -- a coordinate fold
        rows.append(row)
        # #0439 recorded the checker as SILENT at every pivot. Read what it says, per slot.
        said: list[str] = sorted({f.kind for f in result.faults
                                  if slot.start <= f.onset < slot.end})
        print(f"    bar {bar_and_beat(onset=slot.start, metre=metre)[0]:3} {slot.numeral:6} "
              f"{slot.local_key:3} -> out_all {row[0]:2}/{row[1]:<2} "
              f"out_beats {row[2]}/{row[3]}  leading tone sounds {row[4]}  "
              f"checker says {', '.join(said) if said else 'nothing'}")
    return rows, every


def composed_report(*, specs: list[str]) -> list[_Row]:
    """Compose each `<genre>:<key>:<seed>`, measure its pivot half-bars, return the pooled rows."""
    pooled: list[_Row] = []
    baseline: list[_Row] = []
    for spec in specs:
        rows, every = _piece_rows(spec=spec)
        pooled.extend(rows)
        baseline.extend(every)
        print(f"  {spec:24} {_pooled(rows)}")
    print(f"\n  COMPOSED pivot half-bars  {_pooled(pooled)}")
    print(f"  COMPOSED every slot       {_pooled(baseline)}")
    return pooled


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    cut: int = argv.index("--compose") + 1 if "--compose" in argv else len(argv)
    specs: list[str] = argv[cut:]
    print(f"CORPUS {slice_name} -- every interior key seam, against V/<incoming>")
    corpus_report(db=db, slice_name=slice_name)
    if not specs:
        print("\n(no --compose specs given; the composed half of the comparison was not run)")
        return 0
    print("\nCOMPOSED -- every elided pivot slot, against its own planned chord")
    composed_report(specs=specs)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
