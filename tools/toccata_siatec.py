# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Toccata fugues as point sets: SIATEC translational patterns and a salient set cover (Forth & Wiggins 2009).

    .venv\\Scripts\\python.exe tools\\toccata_siatec.py [--fugue 911/2 ...] [--pitch diatonic|semitone]
                                                       [--min-size 6] [--cover-min 0.05] [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\toccata_siatec.py --note <ours.note> --key "G minor" [...]

Why: the outer-line reads (toccata_fragments.md) cannot see an inner voice. SIATEC (Meredith, Lemstrom & Wiggins
2002) needs no voices: every note is a POINT (onset, pitch), and a pattern is a set of points that recurs under one
TRANSLATION (time shift, pitch shift). Translations are exact in time, so a pattern keeps its rhythm -- the invariant
measured in toccata_fragments.md S6.4 -- and with pitch counted in DIATONIC steps (`--pitch diatonic`, the default;
chromatic notes take the level of the scale note below) a translation is a diatonic transposition.

Method, per fugue (the stored movement, up to its last fugue bar):
  1. SIA: every vector from a point to a later one (onset strictly later, or equal with a higher pitch) groups the
     points it translates into the dataset: each group is a maximal translatable pattern (MTP).
  2. An MTP gathers coincidences from all over the piece, so each is cut where its points are more than `_GAP` apart
     in time; a piece of at least `--min-size` points is a candidate pattern (Meredith's compactness, made local).
  3. TEC: for each distinct candidate SHAPE (points relative to its first), every translation that maps all of it into
     the dataset: its occurrences.
  4. Weights (Forth & Wiggins S4): COMPRESSION RATIO = coverage / (|P| + |T| - 1), normalised by the fugue's highest;
     COMPACTNESS = the best occurrence's points over all points in its bounding box (time span x pitch range).
     Weight = the product; a pattern below `_COMPACT_MIN` compactness weighs 0.
  5. Cover (their S3, overlaps allowed): repeatedly take the pattern maximising weight x cover-ratio (its occurrences'
     points not yet covered, over all points not yet covered), until the best cover-ratio falls below `--cover-min`.
     A pattern sharing more than half its covered points with an earlier PRIMARY is that primary's SECONDARY.

Printed per fugue: the points, the candidates, and each selected pattern -- primary or secondary, size, occurrences,
coverage, the rhythm (onset steps in 32nds) and pitch steps of its first occurrence, and the bar.beat of every
occurrence -- then how many points the cover holds and how many PRIMARY patterns it found. Exit code 0 always.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np

from analysis.io.canonical_grid import MovementGrid, movement_grid
from mine_toccata_ideas import _DEGREE_OF, _key
from toccata_fragments import _MOVEMENT_SQL, note_source
from toccata_keys import _SECTION_HOME
from toccata_t1_study import _DB
from toccata_variation import _IDEAS

_UNITS_PER_WHOLE: int = 384         # onsets on a 384th-of-a-whole grid: ornaments to 128ths and 64th triplets land on it
_GAP: int = _UNITS_PER_WHOLE // 2   # an MTP is cut where two of its points lie more than half a bar (4/4) apart
_COMPACT_MIN: float = 0.25          # Forth & Wiggins' compactness floor
_SECONDARY: float = 0.5             # their primary/secondary overlap threshold
_PITCH_SPAN: int = 1 << 10          # vector encoding: pitch steps are offset into [0, _PITCH_SPAN)
_CHUNK: int = 512                   # SIA pairs are built this many origin points at a time
_NOTE_SQL: str = ("SELECT n.onset_tick, n.midiNote FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
                  "LEFT JOIN tNoteJunk j ON j.note = n.ID WHERE a.movement = ? AND j.note IS NULL "
                  "ORDER BY n.onset_tick, n.midiNote")
_KEY_SQL: str = "SELECT key FROM vMovement WHERE ID = ?"


@dataclass(frozen=True)
class Pattern:
    shape: tuple[tuple[int, int], ...]     # (onset, pitch) relative to the first point
    occurrences: tuple[int, ...]           # index of each occurrence's first point in the dataset
    covered: frozenset[int]                # dataset indices of every occurrence's points
    compression: float
    compactness: float


def _pitch(midi: int, tonic: int, mode: str, mode_kind: str) -> int:
    """The point's pitch: semitones, or the diatonic level (a chromatic note takes the scale note below)."""
    if mode_kind == "semitone":
        return midi
    rel: int = midi - tonic
    pc: int = rel % 12
    while pc not in _DEGREE_OF[mode]:
        pc -= 1
    return 7 * (rel // 12) + _DEGREE_OF[mode][pc] - 1


def _points(onsets: list[tuple[int, int]], grid: MovementGrid, last_bar: int, key_text: str,
            mode_kind: str) -> np.ndarray:
    """The fugue's notes, `(onset tick, MIDI pitch)`, as unique (onset unit, pitch) points, sorted, up to its last
    bar."""
    tonic, mode = _key(key_text)
    pts: set[tuple[int, int]] = set()
    for tick, midi in onsets:
        if grid.bar_beat(onset_tick=int(tick))[0] > last_bar:
            continue
        units: Fraction = Fraction(grid.offset(onset_tick=int(tick))) * _UNITS_PER_WHOLE
        assert units.denominator == 1, f"onset {units} off the {_UNITS_PER_WHOLE}-per-whole grid"
        pts.add((int(units), _pitch(int(midi), tonic, mode, mode_kind)))
    return np.array(sorted(pts), dtype=np.int64)


def _keys(pts: np.ndarray) -> np.ndarray:
    return pts[:, 0] * _PITCH_SPAN + pts[:, 1] + _PITCH_SPAN // 2


def _sia(pts: np.ndarray, min_size: int) -> list[np.ndarray]:
    """Candidate patterns: each MTP's origin points, cut at time gaps, pieces of at least min_size points."""
    n: int = len(pts)
    vec_parts: list[np.ndarray] = []
    org_parts: list[np.ndarray] = []
    for lo in range(0, n, _CHUNK):
        i = np.arange(lo, min(n, lo + _CHUNK))
        j = np.arange(n)
        ii, jj = np.meshgrid(i, j, indexing="ij")
        keep = jj > ii
        dt = pts[jj[keep], 0] - pts[ii[keep], 0]
        dp = pts[jj[keep], 1] - pts[ii[keep], 1]
        vec_parts.append(dt * _PITCH_SPAN + dp + _PITCH_SPAN // 2)
        org_parts.append(ii[keep])
    vecs, origins = np.concatenate(vec_parts), np.concatenate(org_parts)
    values, counts = np.unique(vecs, return_counts=True)
    common = np.isin(vecs, values[counts >= min_size])
    vecs, origins = vecs[common], origins[common]
    order = np.lexsort((origins, vecs))
    vecs, origins = vecs[order], origins[order]
    bounds = np.flatnonzero(np.diff(vecs)) + 1
    found: list[np.ndarray] = []
    for group in np.split(origins, bounds):
        if len(group) < min_size:
            continue
        cuts = np.flatnonzero(np.diff(pts[group, 0]) > _GAP) + 1
        found.extend(piece for piece in np.split(group, cuts) if len(piece) >= min_size)
    return found


def _tec(shape: np.ndarray, pts: np.ndarray, keys: np.ndarray) -> np.ndarray:
    """Every dataset index i such that the shape translated to start at point i lies wholly in the dataset."""
    cand = pts - shape[0]
    ok = np.ones(len(pts), dtype=bool)
    for offset in shape[1:] - shape[0]:
        k = _keys(pts + offset)
        pos = np.searchsorted(keys, k)
        pos[pos >= len(keys)] = 0
        ok &= keys[pos] == k
    del cand
    return np.flatnonzero(ok)


def _compactness(occ_pts: np.ndarray, pts: np.ndarray) -> float:
    t0, t1 = occ_pts[:, 0].min(), occ_pts[:, 0].max()
    p0, p1 = occ_pts[:, 1].min(), occ_pts[:, 1].max()
    inside = int(np.count_nonzero((pts[:, 0] >= t0) & (pts[:, 0] <= t1) & (pts[:, 1] >= p0) & (pts[:, 1] <= p1)))
    return len(occ_pts) / inside


def _patterns(pts: np.ndarray, candidates: list[np.ndarray]) -> list[Pattern]:
    keys: np.ndarray = _keys(pts)
    index_of: dict[int, int] = {int(k): i for i, k in enumerate(keys)}
    seen: set[tuple] = set()
    out: list[Pattern] = []
    for cand in candidates:
        shape = pts[cand] - pts[cand[0]]
        sig = tuple(map(tuple, shape.tolist()))
        if sig in seen:
            continue
        seen.add(sig)
        starts = _tec(pts[cand], pts, keys)
        if len(starts) < 2:
            continue
        covered: set[int] = set()
        best: float = 0.0
        for s in starts:
            occ = pts[s] + shape
            covered.update(index_of[int(k)] for k in _keys(occ))
            best = max(best, _compactness(occ, pts))
        out.append(Pattern(shape=sig, occurrences=tuple(int(s) for s in starts), covered=frozenset(covered),
                           compression=len(covered) / (len(sig) + len(starts) - 1), compactness=best))
    return out


def _cover(patterns: list[Pattern], n: int, cover_min: float) -> list[tuple[Pattern, str, int]]:
    """The greedy weighted cover: (pattern, PRIMARY/SECONDARY, its primary's index in the result)."""
    top: float = max((p.compression for p in patterns), default=1.0)
    weight = {id(p): (p.compression / top) * (p.compactness if p.compactness >= _COMPACT_MIN else 0.0)
              for p in patterns}
    uncovered: set[int] = set(range(n))
    chosen: list[tuple[Pattern, str, int]] = []
    while uncovered:
        best = max(patterns, key=lambda p: weight[id(p)] * len(p.covered & uncovered) / len(uncovered))
        ratio: float = len(best.covered & uncovered) / len(uncovered)
        if ratio < cover_min or weight[id(best)] == 0.0:
            break
        uncovered -= best.covered
        primaries = [(i, c) for i, (c, kind, _) in enumerate(chosen) if kind == "PRIMARY"]
        overlap = max(primaries, key=lambda ic: len(ic[1].covered & best.covered), default=None)
        if overlap is not None and len(overlap[1].covered & best.covered) > _SECONDARY * len(best.covered):
            chosen.append((best, "SECONDARY", overlap[0]))
        else:
            chosen.append((best, "PRIMARY", len(chosen)))
    return chosen


def _where(pts: np.ndarray, grid_units: int, beats: int) -> str:
    """bar.beat of a point, from its onset unit (bars counted from the movement's notated start)."""
    bar, rest = divmod(int(pts[0]), grid_units)
    return f"{bar + 1}.{float(1 + Fraction(rest * beats, grid_units)):g}"


def _report(key: str, pts: np.ndarray, candidates: int, chosen: list[tuple[Pattern, str, int]],
            metre: tuple[int, int]) -> None:
    bar_units: int = _UNITS_PER_WHOLE * metre[0] // metre[1]
    covered: set[int] = set().union(*(p.covered for p, _, _ in chosen)) if chosen else set()
    primaries: int = sum(1 for _, kind, _ in chosen if kind == "PRIMARY")
    print(f"\n## {key}: {len(pts)} points, {candidates} candidate shapes; cover holds {len(covered)} points "
          f"({100 * len(covered) / len(pts):.0f}%) in {len(chosen)} patterns, {primaries} PRIMARY")
    print("| # | kind | size | occ | coverage | compr | compact | rhythm (32nds) | pitch steps | at |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for i, (p, kind, parent) in enumerate(chosen):
        shape = np.array(p.shape)
        onsets = np.unique(shape[:, 0])
        rhythm = " ".join(str(Fraction(int(b - a) * 32, _UNITS_PER_WHOLE)) for a, b in zip(onsets, onsets[1:]))
        steps = " ".join(f"{int(b - a):+d}" for a, b in zip(shape[:, 1], shape[1:, 1]))
        at = " ".join(_where(pts[s], bar_units, metre[0]) for s in p.occurrences[:24])
        more = f" (+{len(p.occurrences) - 24})" if len(p.occurrences) > 24 else ""
        label = kind if kind == "PRIMARY" else f"of {parent}"
        print(f"| {i} | {label} | {len(p.shape)} | {len(p.occurrences)} | {len(p.covered)} | {p.compression:.2f} | "
              f"{p.compactness:.2f} | `{rhythm}` | `{steps}` | {at}{more} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fugue", nargs="*", default=sorted(_IDEAS))
    parser.add_argument("--pitch", choices=("diatonic", "semitone"), default="diatonic")
    parser.add_argument("--min-size", type=int, default=6)
    parser.add_argument("--cover-min", type=float, default=0.05)
    parser.add_argument("--db", type=Path, default=_DB)
    parser.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 .note files instead of the corpus")
    parser.add_argument("--key", default=None, help="with --note: its key, e.g. 'G minor', 'Bb major'")
    args = parser.parse_args()
    assert bool(args.note) == bool(args.key), "--note and --key go together"
    print(f"# Toccata fugues, SIATEC cover: pitch {args.pitch}, min size {args.min_size}, cover-ratio floor "
          f"{args.cover_min}, MTPs cut at gaps over {_GAP}/{_UNITS_PER_WHOLE} of a whole")
    # (label, grid, (onset tick, MIDI pitch) per note, last fugue bar or None, key, metre) per fugue read
    sources: list[tuple[str, MovementGrid, list[tuple[int, int]], int | None, str, tuple[int, int]]] = []
    if args.note:
        grid, sounding, _ppq = note_source(args.note)
        sources.append((args.note.name, grid, [(n.on, n.pitch) for n in sounding], None, args.key, (4, 4)))
    else:
        assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
        db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
        for key in args.fugue:
            bwv, ordinal = key.split("/")
            movement, _, _, _ = [r for r in db.execute(_MOVEMENT_SQL, (bwv,)) if r[1] == int(ordinal)][0]
            num, den = db.execute("SELECT time_num, time_den FROM vMovement WHERE ID = ?", (movement,)).fetchone()
            sources.append((key, movement_grid(db, movement), db.execute(_NOTE_SQL, (movement,)).fetchall(),
                            _IDEAS[key][0], _SECTION_HOME.get((bwv, int(ordinal), 1),
                                                             db.execute(_KEY_SQL, (movement,)).fetchone()[0]),
                            (int(num), int(den))))
    for key, grid, onsets, last_bar, key_text, (num, den) in sources:
        pts: np.ndarray = _points(onsets, grid, last_bar or 10 ** 6, key_text, args.pitch)
        candidates: list[np.ndarray] = _sia(pts, args.min_size)
        patterns: list[Pattern] = _patterns(pts, candidates)
        _report(key, pts, len(patterns), _cover(patterns, len(pts), args.cover_min), (int(num), int(den)))


if __name__ == "__main__":
    main()
