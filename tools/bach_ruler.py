"""A Bach-distribution ruler — a DIAGNOSTIC, never an objective.

Reads .note dumps and reports two surface-statistics measures against the Bach
sample corpus (docs/Tier6_Reference/andante/viterbi/bachsamples):

  1. per-piece distance   KL( piece || Bach-corpus )       -- "is this piece in idiom?"
  2. inter-piece variety  mean pairwise JS within a set    -- "is the SET varied?" (the #0070 question)

over three transposition-aware feature streams: directed melodic interval and
duration (both transposition-invariant -- clean), and pitch class (key-dependent
-- confounded when the set shares keys; read with that caveat).

This is a ruler, not a knob. The project's named failure mode is driving a
generator toward a measured target (chromatic_planner.md Appendix A.3/A.4:
"maximise measurable structure" and "drive a generator with a learned scorer"
were both explored and DROPPED). Use this to CONFIRM a defect the ear has
already heard -- never as a score to optimise. As of the 2026-06-22 probe the
ear had NOT called rhythm a defect, so no target is set here.

Run:  python tools/bach_ruler.py [piece.note ...]
      (no args -> the shipped example inventions + rtsf fantasias vs Bach)
"""

import math
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO: Path = Path(__file__).resolve().parent.parent
BACH_DIR: Path = REPO / "docs/Tier6_Reference/andante/viterbi/bachsamples"

# Diagnostic parameters (analysis knobs, not engine constants).
_KL_SMOOTHING: float = 0.5      # Laplace smoothing over the union alphabet
_INTERVAL_CLAMP: int = 15       # directed melodic interval clamped to +/- this
_SIXTEENTHS_PER_WHOLE: int = 16  # duration bucket granularity
_FEATURES: tuple[str, ...] = ("interval", "pc", "dur")


def _parse_duration(raw: str) -> float:
    """Durations are decimal ('0.2500') in our dumps, fractions ('1/16') in the
    Bach samples. Parse both; refuse anything else (faulty external data)."""
    if "/" in raw:
        return float(Fraction(raw))
    return float(raw)


def _rows_by_track(note_path: Path) -> dict[str, list[tuple[float, int, float]]]:
    """{track: [(offset, midi, duration), ...]} for every voice in the file."""
    assert note_path.exists(), f"note file not found: {note_path}"
    lines: list[str] = note_path.read_text(encoding="utf-8").splitlines()
    assert lines, f"empty note file: {note_path}"
    header: list[str] = lines[0].split(",")
    assert "offset" in header and "track" in header and "duration" in header, (
        f"note header missing offset/track/duration columns: {note_path}"
    )
    off_i: int = header.index("offset")
    midi_i: int = header.index("midi") if "midi" in header else header.index("midinote")
    dur_i: int = header.index("duration")
    trk_i: int = header.index("track")
    width: int = max(off_i, midi_i, dur_i, trk_i)
    by_track: dict[str, list[tuple[float, int, float]]] = {}
    for line in lines[1:]:
        cells: list[str] = line.split(",")
        if len(cells) <= width:
            continue
        by_track.setdefault(cells[trk_i], [])
        by_track[cells[trk_i]].append(
            (float(cells[off_i]), int(cells[midi_i]), _parse_duration(cells[dur_i]))
        )
    return by_track


def piece_counts(note_path: Path) -> dict[str, Counter]:
    """Pooled-across-voices counts for the three feature streams. Melodic
    intervals are computed WITHIN each voice (sorted by offset), then pooled."""
    by_track: dict[str, list[tuple[float, int, float]]] = _rows_by_track(note_path)
    counts: dict[str, Counter] = {f: Counter() for f in _FEATURES}
    for rows in by_track.values():
        rows.sort(key=lambda r: (r[0], r[1]))
        pitches: list[int] = [m for _o, m, _d in rows]
        for a, b in zip(pitches, pitches[1:]):
            counts["interval"][str(max(-_INTERVAL_CLAMP, min(_INTERVAL_CLAMP, b - a)))] += 1
        for m in pitches:
            counts["pc"][str(m % 12)] += 1
        for _o, _m, d in rows:
            counts["dur"][str(max(1, round(d * _SIXTEENTHS_PER_WHOLE)))] += 1
    return counts


def kl(p: Counter, q: Counter) -> float:
    """KL(P || Q) in bits over the union alphabet with additive smoothing."""
    alphabet: set[str] = set(p) | set(q)
    p_tot: float = sum(p.values()) + _KL_SMOOTHING * len(alphabet)
    q_tot: float = sum(q.values()) + _KL_SMOOTHING * len(alphabet)
    out: float = 0.0
    for sym in alphabet:
        pp: float = (p[sym] + _KL_SMOOTHING) / p_tot
        qq: float = (q[sym] + _KL_SMOOTHING) / q_tot
        out += pp * math.log2(pp / qq)
    return out


def js(p: Counter, q: Counter) -> float:
    """Jensen-Shannon divergence (bits, bounded) between two count dists."""
    alphabet: set[str] = set(p) | set(q)
    p_tot: float = sum(p.values()) or 1
    q_tot: float = sum(q.values()) or 1

    def term(a: float, m: float) -> float:
        return 0.0 if a == 0.0 else a * math.log2(a / m)

    out: float = 0.0
    for sym in alphabet:
        pp: float = p[sym] / p_tot
        qq: float = q[sym] / q_tot
        mm: float = 0.5 * (pp + qq)
        out += 0.5 * term(pp, mm) + 0.5 * term(qq, mm)
    return out


def _pool(counts_list: list[dict[str, Counter]], feature: str) -> Counter:
    pooled: Counter = Counter()
    for c in counts_list:
        pooled.update(c[feature])
    return pooled


def _mean_pairwise(counts_list: list[dict[str, Counter]], feature: str) -> tuple[float, float, float]:
    assert len(counts_list) >= 2, "inter-piece variety needs >= 2 pieces"
    vals: list[float] = [js(a[feature], b[feature]) for a, b in combinations(counts_list, 2)]
    vals.sort()
    return vals[0], sum(vals) / len(vals), vals[-1]


def main() -> None:
    bach_counts: list[tuple[str, dict[str, Counter]]] = [
        (p.stem, piece_counts(p)) for p in sorted(BACH_DIR.glob("*.note"))
    ]
    assert bach_counts, f"no Bach samples under {BACH_DIR}"

    argv: list[str] = sys.argv[1:]
    if argv:
        targets: list[tuple[str, dict[str, Counter]]] = [
            (Path(a).stem, piece_counts(Path(a))) for a in argv
        ]
    else:
        # Homogeneous set by default: inter-piece variety only means something
        # within one genre. Point the tool at a mixed set explicitly if wanted.
        defaults: list[Path] = sorted((REPO / "examples").glob("invention_*.note"))
        targets = [(p.stem, piece_counts(p)) for p in defaults if p.exists()]

    for feature in _FEATURES:
        clean: str = "" if feature != "pc" else "  (key-confounded -- read with care)"
        print(f"\n===== feature: {feature}{clean} =====")
        bach_kls: list[float] = sorted(
            kl(c[feature], _pool([cc for s, cc in bach_counts if s != stem], feature))
            for stem, c in bach_counts
        )
        print(f" Bach per-piece distance (leave-one-out): "
              f"min={bach_kls[0]:.3f} median={bach_kls[len(bach_kls)//2]:.3f} max={bach_kls[-1]:.3f}")
        bvar: tuple[float, float, float] = _mean_pairwise([c for _s, c in bach_counts], feature)
        print(f" Bach inter-piece variety (mean pairwise JS): {bvar[1]:.3f}")

        full_ref: Counter = _pool([c for _s, c in bach_counts], feature)
        print(" targets -- KL to Bach pool:")
        for label, counts in targets:
            kld: float = kl(counts[feature], full_ref)
            flag: str = "in Bach range" if kld <= bach_kls[-1] else "OUTSIDE Bach range"
            print(f"   {label:<22} KL={kld:.3f}  ({flag})")
        if len(targets) >= 2:
            tvar: tuple[float, float, float] = _mean_pairwise([c for _l, c in targets], feature)
            ratio: float = tvar[1] / bvar[1] if bvar[1] else float("nan")
            print(f" targets inter-piece variety: mean JS={tvar[1]:.3f}  "
                  f"(targets/Bach = {ratio:.2f}; well below 1 => monoculture)")


if __name__ == "__main__":
    main()
