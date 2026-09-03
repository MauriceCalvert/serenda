# lawcheck: M008 analysis/reporting tool -- a flat list of independent per-statistic
# functions building one geometry report; splitting by statement count scatters the
# measurements and buys nothing (operator ruling 2026-08-18, laws.md M008).
# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Measure the GEOMETRY of the extracted opening subjects and emit it as YAML.

`build_subjects` extracts one C-major / A-minor opening subject (+ its bass) per
`corpus/samples/` piece into `corpus/subjects/<composer>/*.note` (gesture work, `.note` not
the DB -- ruling 2026-07-10). This tool reads that whole set and writes a single
corpus-grounded description of its geometry -- pitch AND timing -- for the counterpoint
solver to ground its subject generation on. Its `timing`/`bass` note-value shares are the
SOURCE the solver loads its per-voice mixes from (duration_window.CORPUS_/CS_NOTE_VALUE_SHARE),
and the whole is the calibration target for the head-pool score (`counterpoint.select`).

Every measurement is reported with full statistical detail: a numeric spread is
(n, min, max, mean, median, std, p10, p25, p75, p90, cardinality); a categorical spread is
(count, share) per value plus its cardinality and mode. The engine's own canonical helpers
are reused for the definitions that must agree with the solver -- `is_strong_beat_onset`
(metrical weight), `kopfmotiv_interest` (head memorability), the head band and the plodding
gate -- so the numbers here calibrate the solver's own knobs, not a parallel invention.

The analysis speaks the solver's vocabulary throughout:

  * PITCH as diatonic staff position -- the unwrapped signed contour the head pool
    enumerates (`counterpoint.head.head_shapes`), read on pitch-LEVELS not wrapping degrees.
  * MOTION classified diatonically -- unison / step (2nd) / leap (>= 3rd), the split
    `counterpoint.select` scores, alongside the raw semitone size the physical-leap law reads.
  * TIMING as whole-note note-value classes -- the same {1/16, 1/8, 3/16, 1/4, ...} lattice
    the `DurationWindow` is built on, plus the metrical weight of every onset.

    PYTHONPATH=src .venv\\Scripts\\python.exe tools\\corpus\\analyse_subject_geometry.py \\
        --subjects corpus\\subjects --out data\\counterpoint\\subject_geometry.yaml
"""

import argparse
import logging
import math
import os
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from theory.metre import is_strong_beat_onset

from counterpoint.head import HEAD_MAX_NOTES
from counterpoint.select import kopfmotiv_interest

logger: logging.Logger = logging.getLogger("analyse_subject_geometry")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, "..", ".."))
_DEFAULT_SUBJECTS = os.path.join(_REPO, "corpus", "subjects")
_DEFAULT_OUT = os.path.join(_REPO, "data", "counterpoint", "subject_geometry.yaml")
_COMPOSERS = ("bach", "telemann", "handel", "scarlatti", "vivaldi")

# pitch class -> diatonic staff step within an octave (C=0..B=6). A sharp shares its
# natural's letter (C# reads as C's line), so this is the note's staff position, and the
# difference of two positions is the diatonic interval the solver reasons in.
_PC_TO_DIATONIC: tuple[int, ...] = (0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6)
# The white-key pitch classes -- the diatonic set of BOTH C major and A natural minor
# (they share letters, only the tonic differs). A note outside it is chromatic.
_DIATONIC_PCS: frozenset[int] = frozenset({0, 2, 4, 5, 7, 9, 11})
# Diatonic scale-degree from the tonic -> its semitone offset, so a chromatic note is named
# by the scale position it inflects (1 = raised-1/flat-2 ... 6 = raised-6/flat-7).
_TONIC_PC = {"major": 0, "minor": 9}   # C major, A minor -- the extractor's transposition target

# Note-value classes on the whole-note lattice: binary values, their dots, and the triplet
# family. A measured duration snaps to the nearest of these in log space; one further than
# _SNAP_TOLERANCE (a ratio) from every class is reported separately as irregular.
_NOTE_VALUE_CLASSES: dict[str, Fraction] = {
    "1/64": Fraction(1, 64), "1/32": Fraction(1, 32), "3/64": Fraction(3, 64),
    "1/16": Fraction(1, 16), "3/32": Fraction(3, 32), "1/8": Fraction(1, 8),
    "3/16": Fraction(3, 16), "1/4": Fraction(1, 4), "3/8": Fraction(3, 8),
    "1/2": Fraction(1, 2), "3/4": Fraction(3, 4), "1": Fraction(1),
    "1/24": Fraction(1, 24), "1/12": Fraction(1, 12), "1/6": Fraction(1, 6),
    "1/3": Fraction(1, 3),
}
_SNAP_TOLERANCE: float = 1.06   # accept a class within 6% of the measured value
# Metric onset snapped to this many parts of the bar before the strong-beat read, killing
# decimal-rounding dust in the stored offsets (96 = LCM room for 1/32 and triplet grids).
_ONSET_GRID: int = 96
# The engine's plodding gate and weight gate, restated here so the report names its numbers.
_LONG_NOTE_MIN: Fraction = Fraction(1, 4)   # LONG_NOTE_MIN_DURATION -- the plodding measure
_WEIGHT_GATE: Fraction = Fraction(1, 8)     # add_resolution's long-note gate
_HEAD_SHAPE_TOP: int = 40                   # most-frequent head contours to list
_HEAD_SOURCE_TOP: int = 40                  # most-frequent entries in the mined head-source tables
_ARTIFACT_LEAP_ST: int = 12                 # largest melodic leap kept (an octave): above it is a
                                            # cross-voice envelope jump, not a melodic interval


# --------------------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------------------

class Voice:
    """One monophonic voice reduced to geometry primitives, keyed to the mode's tonic."""

    def __init__(self, mode: str, onsets: list[Fraction], midis: list[int],
                 durations: list[Fraction]) -> None:
        assert len(onsets) == len(midis) == len(durations) >= 1
        self.onsets = onsets
        self.midis = midis
        self.durations = durations
        tonic_pc: int = _TONIC_PC[mode]
        tonic_dia: int = _PC_TO_DIATONIC[tonic_pc]
        # diatonic staff position of each note; pitch-levels are it, zeroed on the first note
        self.dia_pos: list[int] = [7 * (p // 12) + _PC_TO_DIATONIC[p % 12] for p in midis]
        self.pitch_levels: list[int] = [d - self.dia_pos[0] for d in self.dia_pos]
        self.degrees: list[int] = [((d - tonic_dia) % 7) + 1 for d in self.dia_pos]
        # scale position from the tonic in semitones (0..11), and the chromatic inflections
        self.scale_pos: list[int] = [(p - tonic_pc) % 12 for p in midis]
        self.chromatic: list[bool] = [(p % 12) not in _DIATONIC_PCS for p in midis]


class Subject:
    """One extracted subject: the soprano (top line, chords already collapsed to the top) and,
    when the source encodes a distinct bass part, the concurrent bass (lower voice). The
    soprano geometry is exposed directly, so the soprano-facing report reads it unchanged."""

    def __init__(self, composer: str, mode: str, metre: tuple[int, int],
                 soprano: Voice, bass: Voice | None) -> None:
        self.composer = composer
        self.mode = mode
        self.metre = metre
        self.soprano = soprano
        self.bass = bass

    # the soprano IS "the subject" for every soprano-facing section
    onsets = property(lambda self: self.soprano.onsets)
    midis = property(lambda self: self.soprano.midis)
    durations = property(lambda self: self.soprano.durations)
    dia_pos = property(lambda self: self.soprano.dia_pos)
    pitch_levels = property(lambda self: self.soprano.pitch_levels)
    degrees = property(lambda self: self.soprano.degrees)
    scale_pos = property(lambda self: self.soprano.scale_pos)
    chromatic = property(lambda self: self.soprano.chromatic)


def _parse_subject(path: Path, composer: str) -> Subject:
    """Read one subject `.note` into its soprano (track 1) and bass (track 2, absent for a
    single-track source). Defensive: the header must state a usable mode and metre and the
    body must carry offset/midi/duration/track columns -- a malformed subject throws, it is
    never silently defaulted."""
    header: dict[str, str] = {}
    col: dict[str, int] = {}
    by_track: dict[str, tuple[list[Fraction], list[int], list[Fraction]]] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("##"):
            parts = stripped[2:].strip().split(" ", 1)
            header[parts[0].lower()] = parts[1] if len(parts) > 1 else ""
            continue
        if not col:
            col = {name.strip().lower(): i for i, name in enumerate(stripped.split(","))}
            assert {"offset", "midi", "duration", "track"} <= set(col), (
                f"{path.name}: header row lacks offset/midi/duration/track columns")
            continue
        cells = stripped.split(",")
        track = cells[col["track"]].strip()
        o, m, d = by_track.setdefault(track, ([], [], []))
        o.append(Fraction(cells[col["offset"]]))
        m.append(int(cells[col["midi"]]))
        d.append(Fraction(cells[col["duration"]]))
    mode = header.get("infermode", "").strip().lower()
    assert mode in _TONIC_PC, f"{path.name}: unusable infermode {mode!r}"
    num, den = header.get("timenum", ""), header.get("timeden", "")
    assert num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0, (
        f"{path.name}: unusable metre {num!r}/{den!r}")
    assert "1" in by_track, f"{path.name}: no subject (track 1) notes"
    soprano = Voice(mode, *by_track["1"])
    bass = Voice(mode, *by_track["2"]) if "2" in by_track else None
    return Subject(composer, mode, (int(num), int(den)), soprano, bass)


def _load(subjects_dir: str) -> list[Subject]:
    root = Path(subjects_dir)
    assert root.is_dir(), f"no extracted subjects at {root}; run build_subjects_cli first"
    subjects: list[Subject] = []
    for composer in _COMPOSERS:
        cdir = root / composer
        if not cdir.is_dir():
            continue
        for note_path in sorted(cdir.glob("*.note")):
            subjects.append(_parse_subject(note_path, composer))
    assert subjects, f"no subject .note files under {root}"
    return subjects


# --------------------------------------------------------------------------------------
# statistics primitives
# --------------------------------------------------------------------------------------

def _round(x: float, places: int = 4) -> float:
    return round(float(x), places)


def describe(xs: list[float], places: int = 4) -> dict[str, object]:
    """Full numeric spread of *xs*."""
    assert xs, "describe of empty sample"
    s = sorted(xs)
    n = len(s)
    mean = sum(s) / n
    var = sum((x - mean) ** 2 for x in s) / n
    return {
        "n": n,
        "min": _round(s[0], places),
        "max": _round(s[-1], places),
        "mean": _round(mean, places),
        "median": _round(_percentile(s, 0.50), places),
        "std": _round(math.sqrt(var), places),
        "p10": _round(_percentile(s, 0.10), places),
        "p25": _round(_percentile(s, 0.25), places),
        "p75": _round(_percentile(s, 0.75), places),
        "p90": _round(_percentile(s, 0.90), places),
        "cardinality": len({_round(x, places) for x in s}),
    }


def _percentile(sorted_xs: list[float], q: float) -> float:
    """Linear-interpolated percentile (q in [0,1]) of an already-sorted sample."""
    if len(sorted_xs) == 1:
        return sorted_xs[0]
    pos = q * (len(sorted_xs) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * (pos - lo)


def histogram(values: list[object], top: int | None = None) -> dict[str, object]:
    """Categorical spread: per value (count, share), plus cardinality, mode and total.
    Values are listed most-frequent first; *top* keeps only the leading entries and reports
    the tail's coverage so a truncation is never silent."""
    counter = Counter(str(v) for v in values)
    total = sum(counter.values())
    ranked = counter.most_common()
    kept = ranked if top is None else ranked[:top]
    dist: dict[str, object] = {
        k: {"count": c, "share": _round(c / total, 5)} for k, c in kept
    }
    out: dict[str, object] = {
        "total": total,
        "cardinality": len(counter),
        "mode": ranked[0][0],
        "distribution": dist,
    }
    if top is not None and len(ranked) > top:
        tail = sum(c for _, c in ranked[top:])
        out["listed_coverage"] = _round(sum(c for _, c in kept) / total, 5)
        out["tail_count"] = tail
    return out


def _snap_duration(dur: Fraction) -> str:
    """The note-value class nearest *dur* in log space, or 'irregular' if none is within
    tolerance -- so triplet and dotted values land on their own class, not a wrong binary one."""
    x = float(dur)
    best_name, best_ratio = "irregular", _SNAP_TOLERANCE
    for name, val in _NOTE_VALUE_CLASSES.items():
        ratio = max(x, float(val)) / min(x, float(val))
        if ratio < best_ratio:
            best_name, best_ratio = name, ratio
    return best_name


def _snap_onset(onset: Fraction) -> Fraction:
    """Onset snapped onto the shared 1/_ONSET_GRID-of-a-whole-note lattice, exact for the
    strong-beat read."""
    return Fraction(round(float(onset) * _ONSET_GRID), _ONSET_GRID)


# --------------------------------------------------------------------------------------
# geometry extraction
# --------------------------------------------------------------------------------------

def _motion(voice: "Subject | Voice") -> list[tuple[int, int]]:
    """Per transition, (diatonic step, semitone) signed differences of consecutive notes.
    Reads .dia_pos/.midis, so it serves the soprano (via Subject) or a bare Voice."""
    return [
        (voice.dia_pos[i + 1] - voice.dia_pos[i], voice.midis[i + 1] - voice.midis[i])
        for i in range(len(voice.midis) - 1)
    ]


def _reversals(pitch_levels: list[int]) -> int:
    """Direction reversals in the contour (the select-score signal), counted on nonzero moves."""
    signs = [(b > a) - (b < a) for a, b in zip(pitch_levels, pitch_levels[1:])]
    nonzero = [s for s in signs if s != 0]
    return sum(1 for i in range(1, len(nonzero)) if nonzero[i] != nonzero[i - 1])


def _contour_class(pitch_levels: list[int]) -> str:
    """Coarse whole-subject shape from where its extremes fall."""
    n = len(pitch_levels)
    if n < 2 or max(pitch_levels) == min(pitch_levels):
        return "static"
    hi, lo = pitch_levels.index(max(pitch_levels)), pitch_levels.index(min(pitch_levels))
    net = pitch_levels[-1] - pitch_levels[0]
    interior_peak = 0 < hi < n - 1
    interior_trough = 0 < lo < n - 1
    if interior_peak and not interior_trough:
        return "arch"
    if interior_trough and not interior_peak:
        return "valley"
    if net > 0:
        return "rising"
    if net < 0:
        return "falling"
    return "other"


def _head_levels(subject: Subject) -> list[int]:
    """The head's pitch-level contour: the first up-to-HEAD_MAX_NOTES notes, zeroed on note 0
    (the shape the head pool enumerates and the select score reads)."""
    return subject.pitch_levels[:HEAD_MAX_NOTES]


def _max_same_run(classes: list[str]) -> int:
    """Longest run of one note-value class -- the running-note signature."""
    best = run = 1
    for i in range(1, len(classes)):
        run = run + 1 if classes[i] == classes[i - 1] else 1
        best = max(best, run)
    return best


# --------------------------------------------------------------------------------------
# report assembly
# --------------------------------------------------------------------------------------

def _subject_scalars(subjects: list[Subject]) -> dict[str, object]:
    """Per-subject scalar geometry, each as a full numeric spread."""
    note_count, span, ambitus_st, ambitus_dia = [], [], [], []
    low, high, mean_midi = [], [], []
    distinct_deg, distinct_dur, reversal = [], [], []
    chrom_count, chrom_rate, long_frac = [], [], []
    leap_count, leap_rate, step_rate, repeat_rate = [], [], [], []
    max_leap_st, max_leap_dia = [], []
    head_interest = []
    plodding = []
    for s in subjects:
        n = len(s.midis)
        note_count.append(n)
        span.append(float(sum(s.durations, Fraction(0))))
        ambitus_st.append(max(s.midis) - min(s.midis))
        ambitus_dia.append(max(s.dia_pos) - min(s.dia_pos))
        low.append(min(s.midis))
        high.append(max(s.midis))
        mean_midi.append(sum(s.midis) / n)
        distinct_deg.append(len(set(s.degrees)))
        distinct_dur.append(len({_snap_duration(d) for d in s.durations}))
        reversal.append(_reversals(s.pitch_levels))
        chrom_count.append(sum(s.chromatic))
        chrom_rate.append(sum(s.chromatic) / n)
        lf = sum(1 for d in s.durations if d >= _LONG_NOTE_MIN) / n
        long_frac.append(lf)
        plodding.append(1 if lf > 0.6 else 0)
        moves = _motion(s)
        if moves:
            leaps = [m for m in moves if abs(m[0]) >= 2]
            steps = [m for m in moves if abs(m[0]) == 1]
            repeats = [m for m in moves if m[0] == 0]
            leap_count.append(len(leaps))
            leap_rate.append(len(leaps) / len(moves))
            step_rate.append(len(steps) / len(moves))
            repeat_rate.append(len(repeats) / len(moves))
            max_leap_dia.append(max(abs(m[0]) for m in moves))
            max_leap_st.append(max(abs(m[1]) for m in moves))
        head_interest.append(kopfmotiv_interest(_head_levels(s)))
    return {
        "note_count": describe([float(x) for x in note_count]),
        "total_span_wholenotes": describe(span),
        "ambitus_semitones": describe([float(x) for x in ambitus_st]),
        "ambitus_diatonic_steps": describe([float(x) for x in ambitus_dia]),
        "lowest_midi": describe([float(x) for x in low]),
        "highest_midi": describe([float(x) for x in high]),
        "mean_midi": describe(mean_midi),
        "distinct_degrees_used": describe([float(x) for x in distinct_deg]),
        "distinct_note_values_used": describe([float(x) for x in distinct_dur]),
        "direction_reversals": describe([float(x) for x in reversal]),
        "chromatic_note_count": describe([float(x) for x in chrom_count]),
        "chromatic_rate": describe(chrom_rate),
        "plodding_share": _round(sum(plodding) / len(plodding), 4),
        "long_note_fraction": describe(long_frac),
        "leaps_per_subject": describe([float(x) for x in leap_count]),
        "leap_rate": describe(leap_rate),
        "step_rate": describe(step_rate),
        "repeat_rate": describe(repeat_rate),
        "max_leap_semitones": describe([float(x) for x in max_leap_st]),
        "max_leap_diatonic_steps": describe([float(x) for x in max_leap_dia]),
        "head_interest_score": describe(head_interest),
    }


def _pitch(subjects: list[Subject]) -> dict[str, object]:
    opening_deg = [s.degrees[0] for s in subjects]
    final_deg = [s.degrees[-1] for s in subjects]
    all_deg = [d for s in subjects for d in s.degrees]
    scale_pos = [p for s in subjects for p in s.scale_pos]
    chrom_pos = [p for s in subjects for p, c in zip(s.scale_pos, s.chromatic) if c]
    all_midi = [m for s in subjects for m in s.midis]
    return {
        "opening_degree": histogram(opening_deg),
        "final_degree": histogram(final_deg),
        "degree_usage_all_notes": histogram(all_deg),
        "scale_position_from_tonic_semitones": histogram(scale_pos),
        "chromatic_scale_positions": histogram(chrom_pos) if chrom_pos else {"total": 0},
        "register_midi_all_notes": describe([float(x) for x in all_midi]),
    }


def _timing(subjects: list[Subject]) -> dict[str, object]:
    classes = [_snap_duration(d) for s in subjects for d in s.durations]
    continuous = [float(d) for s in subjects for d in s.durations]
    weight_gate_share = sum(1 for d in continuous if d >= float(_WEIGHT_GATE)) / len(continuous)
    open2, open3, bigram = [], [], []
    density, per_bar, longest_pos, shortest_pos, same_run = [], [], [], [], []
    for s in subjects:
        cls = [_snap_duration(d) for d in s.durations]
        open2.append("|".join(cls[:2]))
        open3.append("|".join(cls[:3]))
        for a, b in zip(cls, cls[1:]):
            bigram.append(f"{a}->{b}")
        total = float(sum(s.durations, Fraction(0)))
        density.append(len(s.midis) / total)
        per_bar.append(len(s.midis) / (total / float(Fraction(*s.metre))))
        n = len(s.durations)
        if n > 1:
            longest_pos.append(max(range(n), key=lambda i: s.durations[i]) / (n - 1))
            shortest_pos.append(min(range(n), key=lambda i: s.durations[i]) / (n - 1))
        same_run.append(_max_same_run(cls))
    return {
        "note_value_class_share": histogram(classes),
        "note_value_continuous_wholenotes": describe(continuous),
        "weight_gate_share_ge_eighth": _round(weight_gate_share, 4),
        "opening_rhythm_first2": histogram(open2, top=25),
        "opening_rhythm_first3": histogram(open3, top=30),
        "note_value_bigram": histogram(bigram, top=30),
        "onset_density_notes_per_wholenote": describe(density),
        "notes_per_bar": describe(per_bar),
        "longest_note_position_normalised": describe(longest_pos),
        "shortest_note_position_normalised": describe(shortest_pos),
        "max_same_value_run": describe([float(x) for x in same_run]),
        "metric_placement": _metric_placement(subjects),
    }


def _metric_placement(subjects: list[Subject]) -> dict[str, object]:
    """Where onsets fall against the metre -- the solver's `is_strong_beat_onset` read, plus
    the agogic-accent alignment (do the long notes sit on strong beats?)."""
    strong = onbeat = downbeat = total = 0
    long_on_strong = long_total = 0
    leap_land_strong = leap_land_total = 0
    bar_positions: list[str] = []
    for s in subjects:
        num, den = s.metre
        bar_len = Fraction(num, den)
        beat_unit = Fraction(1, den)
        moves = _motion(s)
        for i, onset in enumerate(s.onsets):
            snapped = _snap_onset(onset)
            total += 1
            is_strong = is_strong_beat_onset(onset=snapped, metre=s.metre)
            strong += is_strong
            bar_off = snapped % bar_len
            beat_pos = bar_off / beat_unit
            onbeat += 1 if beat_pos == int(beat_pos) else 0
            downbeat += 1 if bar_off == 0 else 0
            bar_positions.append(str(Fraction(round(float(bar_off / bar_len) * 16), 16)))
            if s.durations[i] >= _WEIGHT_GATE:
                long_total += 1
                long_on_strong += is_strong
            if i > 0 and abs(moves[i - 1][0]) >= 2:      # this note is a leap arrival
                leap_land_total += 1
                leap_land_strong += is_strong
    return {
        "strong_beat_share": _round(strong / total, 4),
        "on_beat_share": _round(onbeat / total, 4),
        "downbeat_share": _round(downbeat / total, 4),
        "offbeat_share": _round(1 - onbeat / total, 4),
        "long_note_on_strong_share": _round(long_on_strong / long_total, 4) if long_total else None,
        "leap_arrival_on_strong_share": _round(leap_land_strong / leap_land_total, 4)
        if leap_land_total else None,
        "onset_position_in_bar_sixteenths": histogram(bar_positions),
    }


def _leaps(subjects: list[Subject]) -> dict[str, object]:
    """Leap geometry: how often, how big, where, and how resolved (design language of
    `counterpoint.select` for size/direction and `melodic_resolution` for the recovery)."""
    all_moves = 0
    leap_dia, leap_st, leap_dir = [], [], []
    leap_pos_norm: list[float] = []
    leap_index: list[int] = []
    opening_leap = subj = 0
    post_step_opp = post_total = 0
    pre_step = pre_total = 0
    for s in subjects:
        subj += 1
        moves = _motion(s)
        all_moves += len(moves)
        if moves and abs(moves[0][0]) >= 2:
            opening_leap += 1
        for i, (dia, st) in enumerate(moves):
            if abs(dia) < 2:
                continue
            leap_dia.append(abs(dia))
            leap_st.append(abs(st))
            leap_dir.append("up" if st > 0 else "down")
            leap_index.append(i)
            leap_pos_norm.append(i / (len(moves) - 1) if len(moves) > 1 else 0.0)
            # recovery: the move AFTER the leap a step against the leap's direction
            if i + 1 < len(moves):
                post_total += 1
                nxt = moves[i + 1][0]
                if abs(nxt) == 1 and (nxt > 0) != (dia > 0):
                    post_step_opp += 1
            # approach: the move BEFORE the leap a step
            if i - 1 >= 0:
                pre_total += 1
                if abs(moves[i - 1][0]) == 1:
                    pre_step += 1
    dir_counts = Counter(leap_dir)
    n_leaps = len(leap_dia)
    return {
        "overall_leap_share_of_transitions": _round(n_leaps / all_moves, 4),
        "subjects_opening_with_a_leap_share": _round(opening_leap / subj, 4),
        "leap_size_diatonic_steps": describe([float(x) for x in leap_dia]),
        "leap_size_semitones": describe([float(x) for x in leap_st]),
        "leap_size_diatonic_histogram": histogram(leap_dia),
        "leap_size_semitone_histogram": histogram(leap_st),
        "leap_direction_share": {
            "up": _round(dir_counts["up"] / n_leaps, 4),
            "down": _round(dir_counts["down"] / n_leaps, 4),
        },
        "leap_position_normalised": describe(leap_pos_norm),
        "leap_by_transition_index": histogram(leap_index),
        "post_leap_step_opposite_share": _round(post_step_opp / post_total, 4) if post_total else None,
        "pre_leap_approached_by_step_share": _round(pre_step / pre_total, 4) if pre_total else None,
    }


def _intervals(subjects: list[Subject]) -> dict[str, object]:
    signed_dia, signed_st, abs_dia = [], [], []
    open_dia, open_st = [], []
    repeat = step = leap = 0
    up = down = same = 0
    for s in subjects:
        moves = _motion(s)
        if moves:
            open_dia.append(moves[0][0])
            open_st.append(moves[0][1])
        for dia, st in moves:
            signed_dia.append(dia)
            signed_st.append(st)
            abs_dia.append(abs(dia))
            if dia == 0:
                repeat += 1
                same += 1
            else:
                if st > 0:
                    up += 1
                elif st < 0:
                    down += 1
                else:
                    same += 1
                if abs(dia) == 1:
                    step += 1
                else:
                    leap += 1
    total = repeat + step + leap
    dirtotal = up + down + same
    return {
        "motion_type_share": {
            "repeat": _round(repeat / total, 4),
            "step": _round(step / total, 4),
            "leap": _round(leap / total, 4),
        },
        "direction_share": {
            "up": _round(up / dirtotal, 4),
            "down": _round(down / dirtotal, 4),
            "same": _round(same / dirtotal, 4),
        },
        "signed_diatonic_step_histogram": histogram(signed_dia),
        "signed_semitone_histogram": histogram(signed_st),
        "abs_diatonic_class_histogram": histogram(abs_dia),
        "opening_interval_diatonic_histogram": histogram(open_dia),
        "opening_interval_semitone_histogram": histogram(open_st),
    }


def _contour(subjects: list[Subject]) -> dict[str, object]:
    net_dir, cclass, reversal = [], [], []
    head_shapes, head3, head4 = [], [], []
    for s in subjects:
        net = s.pitch_levels[-1] - s.pitch_levels[0]
        net_dir.append("ascending" if net > 0 else "descending" if net < 0 else "flat")
        cclass.append(_contour_class(s.pitch_levels))
        reversal.append(_reversals(s.pitch_levels))
        head_shapes.append(tuple(_head_levels(s)))
        head3.append(tuple(s.pitch_levels[:3]))
        head4.append(tuple(s.pitch_levels[:4]))
    return {
        "net_direction_share": histogram(net_dir),
        "whole_subject_contour_class": histogram(cclass),
        "reversal_count_histogram": histogram(reversal),
        "head_shape_top": histogram(head_shapes, top=_HEAD_SHAPE_TOP),
        "head3_shape_top": histogram(head3, top=25),
        "head4_shape_top": histogram(head4, top=25),
    }


def _head(subjects: list[Subject]) -> dict[str, object]:
    """The head-pool calibration: what the first 3-6 notes of a real subject actually do."""
    head_n, head_span, head_net = [], [], []
    for s in subjects:
        k = min(len(s.midis), HEAD_MAX_NOTES)
        head_n.append(k)
        head_span.append(float(sum(s.durations[:k], Fraction(0))))
        net = s.pitch_levels[k - 1] - s.pitch_levels[0]
        head_net.append("ascending" if net > 0 else "descending" if net < 0 else "flat")
    return {
        "head_note_count": describe([float(x) for x in head_n]),
        "head_span_wholenotes": describe(head_span),
        "head_net_direction_share": histogram(head_net),
    }


def _bach_clean(subjects: list[Subject]) -> list[Subject]:
    """Bach subjects free of the cross-voice artifact: their largest melodic leap is at most an
    octave (_ARTIFACT_LEAP_ST semitones). The head-source tables draw from this set so a
    homophonic opening's cross-voice jump (the caveat's ~60-semitone tail) never enters the
    mined head vocabulary."""
    out: list[Subject] = []
    for s in subjects:
        if s.composer != "bach":
            continue
        moves = _motion(s)
        if moves and max(abs(st) for _, st in moves) > _ARTIFACT_LEAP_ST:
            continue
        out.append(s)
    return out


def _note_value_by_position(clean: list[Subject]) -> dict[str, object]:
    """Note-value class distribution per IN-BAR position (sixteenths of the bar), and split by the
    solver's strong-beat read -- the metric-conditioned rhythm table stage H draws its cells from.
    Correct only because the anacrusis fix rebased every onset onto the true bar grid (a pickup no
    longer masquerades as a downbeat)."""
    by_pos: dict[str, list[str]] = {}
    by_strong: dict[str, list[str]] = {"strong": [], "weak": []}
    for s in clean:
        num, den = s.metre
        bar_len = Fraction(num, den)
        for onset, dur in zip(s.onsets, s.durations):
            snapped = _snap_onset(onset)
            bar_off = snapped % bar_len
            key = str(Fraction(round(float(bar_off / bar_len) * 16), 16))
            cls = _snap_duration(dur)
            by_pos.setdefault(key, []).append(cls)
            side = "strong" if is_strong_beat_onset(onset=snapped, metre=s.metre) else "weak"
            by_strong[side].append(cls)
    positions = {k: histogram(v) for k, v in sorted(by_pos.items(), key=lambda kv: Fraction(kv[0]))}
    return {
        "by_position_sixteenths": positions,
        "by_strong_flag": {k: histogram(v) for k, v in by_strong.items() if v},
    }


def _head_source(subjects: list[Subject]) -> dict[str, object]:
    """The corpus-mined head-source tables (Bach, artifact-filtered) the head-pool rebuild draws
    from (design G2): the most frequent head pitch-level SHAPES and opening RHYTHMS at n = 3..6,
    a signed diatonic-interval BIGRAM for growing 5-/6-note heads a step at a time, and the
    note-value distribution PER IN-BAR POSITION (the anacrusis-corrected metric read stage H
    conditions its rhythm cells on). Distinct from the all-composer `contour`/`timing` tables:
    this set is Bach-only and leap-filtered because it becomes the generator's vocabulary."""
    clean = _bach_clean(subjects)
    assert clean, "no Bach subjects survived the artifact filter; run build_subjects_cli first"
    head_shape_top: dict[str, object] = {}
    opening_rhythm: dict[str, object] = {}
    for n in (3, 4, 5, 6):
        shapes = [tuple(s.pitch_levels[:n]) for s in clean if len(s.pitch_levels) >= n]
        if shapes:  # a length no subject reaches emits no table, never an empty histogram
            head_shape_top[f"head{n}"] = histogram(shapes, top=_HEAD_SOURCE_TOP)
        rhythms = ["|".join(_snap_duration(d) for d in s.durations[:n])
                   for s in clean if len(s.durations) >= n]
        if rhythms:
            opening_rhythm[f"first{n}"] = histogram(rhythms, top=_HEAD_SOURCE_TOP)
    bigram: list[str] = []
    for s in clean:
        steps = [dia for dia, _ in _motion(s)]
        for a, b in zip(steps, steps[1:]):
            bigram.append(f"{a}->{b}")
    out: dict[str, object] = {
        "n_bach_clean": len(clean),
        "filter": f"Bach only; largest melodic leap <= an octave ({_ARTIFACT_LEAP_ST} semitones)",
        "head_shape_top": head_shape_top,
        "opening_rhythm_firstN": opening_rhythm,
        "note_value_by_position": _note_value_by_position(clean),
    }
    if bigram:
        out["signed_diatonic_interval_bigram"] = histogram(bigram, top=_HEAD_SOURCE_TOP)
    return out


def _by_composer(subjects: list[Subject]) -> dict[str, object]:
    out: dict[str, object] = {}
    for composer in _COMPOSERS:
        group = [s for s in subjects if s.composer == composer]
        if not group:
            continue
        note_counts = [float(len(s.midis)) for s in group]
        leap_rates = []
        long_fracs = []
        opening_deg = [s.degrees[0] for s in group]
        durs = [_snap_duration(d) for s in group for d in s.durations]
        for s in group:
            moves = _motion(s)
            if moves:
                leap_rates.append(sum(1 for m in moves if abs(m[0]) >= 2) / len(moves))
            long_fracs.append(sum(1 for d in s.durations if d >= _LONG_NOTE_MIN) / len(s.durations))
        out[composer] = {
            "n_subjects": len(group),
            "note_count_mean": _round(sum(note_counts) / len(note_counts), 3),
            "leap_rate_mean": _round(sum(leap_rates) / len(leap_rates), 4) if leap_rates else None,
            "long_note_fraction_mean": _round(sum(long_fracs) / len(long_fracs), 4),
            "opening_degree_mode": Counter(opening_deg).most_common(1)[0][0],
            "top_note_values": [k for k, _ in Counter(durs).most_common(4)],
        }
    return out


def _voice_motion_shares(voice: Voice) -> tuple[int, int, int]:
    """(repeats, steps, leaps) over a voice's transitions, diatonically classed."""
    r = s = l = 0
    for dia, _ in _motion(voice):
        if dia == 0:
            r += 1
        elif abs(dia) == 1:
            s += 1
        else:
            l += 1
    return r, s, l


def _bass(subjects: list[Subject]) -> dict[str, object]:
    """The BASS voice's own geometry -- the lower-voice numbers the CS/bass rhythm draw must
    use instead of the soprano's. Measured over the subjects that carry a bass (track 2)."""
    basses: list[Voice] = [s.bass for s in subjects if s.bass is not None]
    classes = [_snap_duration(d) for b in basses for d in b.durations]
    continuous = [float(d) for b in basses for d in b.durations]
    note_count, density, net_dir, long_frac = [], [], [], []
    low, high = [], []
    leap_dia_all: list[int] = []
    r_tot = s_tot = l_tot = 0
    for b in basses:
        note_count.append(float(len(b.midis)))
        span = float(sum(b.durations, Fraction(0)))
        density.append(len(b.midis) / span if span else 0.0)
        net = b.pitch_levels[-1] - b.pitch_levels[0]
        net_dir.append("ascending" if net > 0 else "descending" if net < 0 else "flat")
        long_frac.append(sum(1 for d in b.durations if d >= _LONG_NOTE_MIN) / len(b.durations))
        low.append(float(min(b.midis)))
        high.append(float(max(b.midis)))
        r, st, lp = _voice_motion_shares(b)
        r_tot += r; s_tot += st; l_tot += lp
        leap_dia_all += [abs(dia) for dia, _ in _motion(b) if abs(dia) >= 2]
    move_total = r_tot + s_tot + l_tot
    return {
        "n_subjects_with_bass": len(basses),
        "note_value_class_share": histogram(classes),
        "note_value_continuous_wholenotes": describe(continuous),
        "note_count": describe(note_count),
        "onset_density_notes_per_wholenote": describe(density),
        "motion_type_share": {
            "repeat": _round(r_tot / move_total, 4),
            "step": _round(s_tot / move_total, 4),
            "leap": _round(l_tot / move_total, 4),
        },
        "leap_size_diatonic_steps": describe([float(x) for x in leap_dia_all]) if leap_dia_all else None,
        "long_note_fraction": describe(long_frac),
        "lowest_midi": describe(low),
        "highest_midi": describe(high),
        "net_direction_share": histogram(net_dir),
        "metric_placement": _bass_metric(subjects),
    }


def _bass_metric(subjects: list[Subject]) -> dict[str, object]:
    """Strong-beat / on-beat placement of the bass onsets, read with the solver's own metre."""
    strong = onbeat = total = 0
    for s in subjects:
        if s.bass is None:
            continue
        num, den = s.metre
        beat_unit = Fraction(1, den)
        for onset in s.bass.onsets:
            snapped = _snap_onset(onset)
            total += 1
            strong += is_strong_beat_onset(onset=snapped, metre=s.metre)
            beat_pos = (snapped % Fraction(num, den)) / beat_unit
            onbeat += 1 if beat_pos == int(beat_pos) else 0
    return {
        "strong_beat_share": _round(strong / total, 4),
        "on_beat_share": _round(onbeat / total, 4),
        "offbeat_share": _round(1 - onbeat / total, 4),
    }


def _bass_sounding_at(bass: Voice, onset: Fraction) -> int | None:
    """The bass midi sounding at *onset*: the last bass note that has started by then, or None
    when the bass has not yet entered."""
    pitch: int | None = None
    for o, m in zip(bass.onsets, bass.midis):
        if o <= onset:
            pitch = m
        else:
            break
    return pitch


def _relationship(subjects: list[Subject]) -> dict[str, object]:
    """The two-voice relationship -- the direct soprano-vs-bass comparison that names WHY the
    bass must move slower, plus the vertical intervals and part-motion between them."""
    ratio_median_dur: list[float] = []
    ratio_density: list[float] = []
    vert_class: list[int] = []          # vertical interval mod octave (semitone class)
    vert_signed: list[int] = []         # soprano - bass, semitones (negative = crossing)
    crossing = vert_total = 0
    contrary = parallel = oblique = motion_total = 0
    for s in subjects:
        if s.bass is None:
            continue
        sop, bass = s.soprano, s.bass
        s_dur = sorted(sop.durations)[len(sop.durations) // 2]
        b_dur = sorted(bass.durations)[len(bass.durations) // 2]
        ratio_median_dur.append(float(b_dur / s_dur))
        s_span = float(sum(sop.durations, Fraction(0)))
        b_span = float(sum(bass.durations, Fraction(0)))
        if s_span and b_span:
            ratio_density.append((len(sop.midis) / s_span) / (len(bass.midis) / b_span))
        prev_sop: int | None = None
        prev_bass: int | None = None
        for onset, smidi in zip(sop.onsets, sop.midis):
            bmidi = _bass_sounding_at(bass, onset)
            if bmidi is None:
                continue
            iv = smidi - bmidi
            vert_total += 1
            vert_signed.append(iv)
            vert_class.append(iv % 12)
            crossing += 1 if iv < 0 else 0
            if prev_sop is not None and prev_bass is not None:
                ds = smidi - prev_sop
                db = bmidi - prev_bass
                if ds != 0 and db != 0:
                    motion_total += 1
                    if (ds > 0) != (db > 0):
                        contrary += 1
                    else:
                        parallel += 1
                elif ds != 0 or db != 0:
                    motion_total += 1
                    oblique += 1
            prev_sop, prev_bass = smidi, bmidi
    return {
        "bass_over_soprano_median_duration_ratio": describe(ratio_median_dur),
        "soprano_over_bass_onset_density_ratio": describe(ratio_density),
        "vertical_interval_class_share": histogram(vert_class),
        "vertical_interval_semitones": describe([float(v) for v in vert_signed]),
        "voice_crossing_share": _round(crossing / vert_total, 4) if vert_total else None,
        "part_motion_share": {
            "contrary": _round(contrary / motion_total, 4) if motion_total else None,
            "parallel_or_similar": _round(parallel / motion_total, 4) if motion_total else None,
            "oblique": _round(oblique / motion_total, 4) if motion_total else None,
        },
    }


def build_report(subjects: list[Subject]) -> dict[str, object]:
    n_notes = sum(len(s.midis) for s in subjects)
    return {
        "meta": {
            "description": "Geometry of the extracted opening subjects (corpus/subjects/), "
                           "measured for the counterpoint solver. Numeric spreads are "
                           "(n,min,max,mean,median,std,p10,p25,p75,p90,cardinality); "
                           "categorical spreads are (count,share) per value.",
            "source": "corpus/subjects/<composer>/*.note (build_subjects, C major / A minor)",
            "voices": "Each subject is 2 voices: track 1 SOPRANO (the subject, top line) and, when "
                      "the source has a distinct bass part, track 2 BASS (lowest-register track). The "
                      "top-level sections describe the SOPRANO; the `bass` and `two_voice_relationship` "
                      "sections describe the lower voice and how it relates -- the numbers the CS/bass "
                      "rhythm draw must use so the bass stops matching the soprano's speed.",
            "caveat": "The soprano is the TOP LINE across the whole opening texture (each attack's "
                      "highest note; chords collapsed to the top). For a monophonic entry this is the "
                      "true subject; where the opening is homophonic a few consecutive attacks jump "
                      "between what were different voices -- so the extreme tail (max_leap/ambitus up to "
                      "~60 semitones) is a cross-voice artifact, not melodic motion. The BASS is read "
                      "from a single low track, so it is not subject to that artifact. Read the tails as "
                      "an upper envelope, not a melodic target.",
            "convention": {
                "degrees": "1-based diatonic (tonic=1, leading tone=7)",
                "pitch_levels": "unwrapped signed diatonic staff steps, note 0 = 0",
                "durations": "whole-note units (1/4 = crotchet)",
                "motion": "diatonic: unison=0, step=2nd (|1|), leap=3rd+ (|>=2|)",
                "strong_beat": "theory.metre.is_strong_beat_onset (the solver's own read)",
                "head_interest": "counterpoint.select.kopfmotiv_interest on head pitch-levels",
                "vertical_interval": "soprano midi - bass midi at each soprano onset (negative = crossing)",
            },
            "n_subjects": len(subjects),
            "n_subjects_with_bass": sum(1 for s in subjects if s.bass is not None),
            "n_notes": n_notes,
        },
        "corpus": {
            "by_composer": {c: sum(1 for s in subjects if s.composer == c) for c in _COMPOSERS},
            "by_mode": {
                "major": sum(1 for s in subjects if s.mode == "major"),
                "minor": sum(1 for s in subjects if s.mode == "minor"),
            },
            "by_metre": histogram([f"{s.metre[0]}/{s.metre[1]}" for s in subjects]),
            "note_count_distribution": histogram([len(s.midis) for s in subjects]),
        },
        "subject_scalars": _subject_scalars(subjects),
        "pitch": _pitch(subjects),
        "timing": _timing(subjects),
        "leaps": _leaps(subjects),
        "intervals": _intervals(subjects),
        "contour": _contour(subjects),
        "head": _head(subjects),
        "head_source": _head_source(subjects),
        "bass": _bass(subjects),
        "two_voice_relationship": _relationship(subjects),
        "by_composer_summary": _by_composer(subjects),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Measure the geometry of the extracted subjects into a YAML.")
    parser.add_argument("--subjects", default=_DEFAULT_SUBJECTS,
                        help="extracted-subjects dir (default: corpus/subjects)")
    parser.add_argument("--out", default=_DEFAULT_OUT,
                        help="output YAML path (default: data/counterpoint/subject_geometry.yaml)")
    args = parser.parse_args()
    subjects = _load(args.subjects)
    logger.info("loaded %d subjects (%d notes)", len(subjects),
                sum(len(s.midis) for s in subjects))
    report = build_report(subjects)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "# Subject geometry -- MEASURED from corpus/subjects/ by "
        "tools/corpus/analyse_subject_geometry.py.\n"
        "# Corpus-grounded description of the extracted opening subjects for the "
        "counterpoint solver.\n"
        "# Regenerate; do not hand-edit. Numbers are provenance, not authored knobs.\n"
    )
    out.write_text(header + yaml.safe_dump(report, sort_keys=False, allow_unicode=True,
                                           default_flow_style=False, width=100),
                   encoding="utf-8")
    logger.info("wrote %s", out)


if __name__ == "__main__":
    main()
