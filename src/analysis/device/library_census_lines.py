# Degree convention: 1-based (tonic=1, leading tone=7)

"""THE LIBRARY COMPOSER'S CENSUS REPORT, part 2: the composed line against J.S. Bach (subject_quality_first.md
P6 verification item 2 and addendum A11) -- its operations, its SEQ steps, its holds, its shape and its close --
over one frame length's admitted records (analysis.device.library_census). Part 1 (what was composed and refused,
the figures and the metre) is analysis.device.library_census_report.

Bach's side is read from his tables where they hold it -- the spin table's k per band, hold odds and SEQ steps
at each head length (counterpoint.spin_table), his subject endings (counterpoint.subject_endings) -- and
otherwise quoted from the addendum's own measurements (_BACH), printed beside ours, never used to decide
anything. A11's SEQ rule compares each head length's observed up / down / same counts with the census's OWN
expectation -- at every SEQ laid, the drawable steps at that seam with Bach's counts, renormalised -- within 3
standard errors; the raw per-h marginals are printed beside it, never as targets.
"""
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from math import sqrt

from common.constants import DIATONIC_DEGREE_COUNT
from counterpoint.spin_table import SPIN_BANDS, spin_tables
from counterpoint.subject_endings import ending_weights
from theory.melodic_leap import SECOND

Record = dict[str, object]
_WAYS: tuple[str, ...] = ("up", "down", "same")
_TONIC_TRIAD: frozenset[int] = frozenset({1, 3, 5})
_ALL_DEGREES: frozenset[int] = frozenset(range(1, DIATONIC_DEGREE_COUNT + 1))
_SEQ_Z_MAX: float = 3.0              # A11: the SEQ step shares within 3 standard errors
_FIRST_SEQ_MAX: float = 0.12         # P6: SEQ as the parsed first operation after the head at most 12%
# The addendum's measured Bach rates (A11, and its metric survey of 531 imitated openings), printed beside ours.
BACH: dict[str, str] = {"into_final": "64%", "ends_first": "6.4%", "ends_leading": "6.6%", "restart_sixth": "7.4%",
                         "arp": "1-bar 18.3% at 50%+, 10.1% at 70%+ (7-12 notes); 2-bar 2.0% at 70%+",
                         "long8": "2.0% of 8th+ notes", "bar2": "8.1% of interior downbeats held"}


def pct(part: int, whole: int) -> str:
    """*part* of *whole* as a percentage with its counts."""
    return f"{100 * part / whole:.1f}% ({part}/{whole})" if whole else f"- (0/{whole})"


def verdict(stop: bool) -> str:
    """A stop rule's verdict."""
    return "STOP" if stop else "pass"


def _median(dist: dict[int, float]) -> int:
    """The median of a distribution {value: weight}."""
    total, run = sum(dist.values()), 0.0
    for value in sorted(dist):
        run += dist[value]
        if run >= total / 2:
            return value
    assert False, f"an empty distribution {dist} has no median"


def _shares(counts: Mapping) -> str:
    """A distribution {value: count or weight} as its shares, in value order."""
    total: float = sum(counts.values())
    return ", ".join(f"{k} {100 * n / total:.0f}%" for k, n in sorted(counts.items())) if total else "-"


def _operations(subjects: Sequence[Record]) -> list[str]:
    """Distinct operations against Bach's k per band (his mixture at our head lengths) -- a DIAGNOSTIC, never a
    gate (subject_quality_first.md "A6 AS AMENDED", 2026-09-30: Bob's read is the gate) -- and the first operation."""
    lines: list[str] = []
    for band in SPIN_BANDS:
        rows = [s for s in subjects if s["band"] == band]
        if not rows:
            continue
        real, drawn = Counter(len(set(s["kinds"])) for s in rows), Counter(s["k"] for s in rows)
        bach: dict[int, float] = defaultdict(float)
        for s in rows:
            ks = spin_tables()[s["h"]].k[band]
            for k, n in ks.items():
                bach[k] += n / sum(ks.values())
        above: str = "above" if _median(dict(real)) > _median(bach) else "not above"
        lines.append(f"  band {band}: n {len(rows)}; distinct operations {_shares(real)} (median {_median(dict(real))}); "
                     f"drawn k {_shares(drawn)}; Bach {_shares(bach)} "
                     f"(median {_median(bach)}) [diagnostic: {above} Bach's median]")
    built, parsed = Counter(s["kinds"][0] for s in subjects), Counter((s["parsed"] or ["none"])[0] for s in subjects)
    seq_first: float = parsed["seq"] / len(subjects)
    return [*lines, f"  first operation after the head, built: {_shares(built)}",
            f"  first operation after the head, parsed: {_shares(parsed)} [{verdict(seq_first > _FIRST_SEQ_MAX)} at SEQ "
            f"12%]", f"  slots per subject {_shares(Counter(len(s['kinds']) for s in subjects))}"]


def _way(step: int) -> str:
    return _WAYS[0] if step > 0 else _WAYS[1] if step < 0 else _WAYS[2]


def _seq(subjects: Sequence[Record]) -> list[str]:
    """A11: each h's SEQ step directions against the census's own renormalised expectation, within 3 SE."""
    lines: list[str] = []
    for h in sorted({h for s in subjects for h, _, _ in s["seq"]}):
        laid = [(step, steps) for s in subjects for hh, step, steps in s["seq"] if hh == h]
        parts: list[str] = []
        for way in _WAYS:
            p = [sum(n for s, n in steps.items() if _way(s) == way) / sum(steps.values()) for _, steps in laid]
            observed, expected, var = sum(_way(step) == way for step, _ in laid), sum(p), sum(x * (1 - x) for x in p)
            z: float = (observed - expected) / sqrt(var) if var else 0.0
            parts.append(f"{way} {observed}/{len(laid)} vs {expected:.1f} (z {z:+.1f}, {verdict(abs(z) > _SEQ_Z_MAX)})")
        raw = Counter()
        for s, n in spin_tables()[h].offered("seq", "step").items():
            raw[_way(int(s))] += n
        lines.append(f"  SEQ steps h={h}: " + "; ".join(parts) + f"; Bach's raw marginal {_shares(raw)}")
    return lines or ["  SEQ steps: no SEQ laid"]


def _shape(subjects: Sequence[Record]) -> list[str]:
    """Holds placed against Bach's odds, realised vs drawn k, ambitus, notes, at-pitch restatements."""
    n: int = len(subjects)
    lines: list[str] = []
    for band in SPIN_BANDS:
        rows = [s for s in subjects if s["band"] == band]
        odds = [s["hold_odds"]["held"] / s["hold_odds"]["total"] for s in rows]
        if rows:
            lines.append(f"  holds, band {band}: placed {pct(sum(s['hold'] for s in rows), len(rows))} vs Bach's "
                         f"odds {100 * sum(odds) / len(odds):.1f}%")
    amb, notes = sorted(s["ambitus"] for s in subjects), sorted(len(s["levels"]) for s in subjects)
    real_k = sum(len(set(s["kinds"])) for s in subjects) / n
    return [*lines, f"  realised distinct operations {real_k:.2f} vs drawn k {sum(s['k'] for s in subjects) / n:.2f}",
            f"  ambitus (semitones) median {amb[n // 2]}, quartiles {amb[n // 4]}-{amb[3 * n // 4]}, max {amb[-1]}",
            f"  notes per subject mean {sum(notes) / n:.2f}, median {notes[n // 2]}, {notes[0]}-{notes[-1]}",
            f"  restatements starting on the head's first pitch {sum(s['at_pitch'] for s in subjects)}"]


def _close(subjects: Sequence[Record]) -> list[str]:
    """The close and the ending against Bach."""
    n: int = len(subjects)
    openings = Counter(s["opening"] for s in subjects)
    off: float = sum(c * (1 - sum(float(ending_weights(_ALL_DEGREES, d)[t]) for t in _TONIC_TRIAD))
                     for d, c in openings.items()) / n
    return [f"  step into the final {pct(sum(abs(s['into_final']) == SECOND for s in subjects), n)} "
            f"(Bach {BACH['into_final']}); ends on its first pitch {pct(sum(s['ends_first'] for s in subjects), n)} "
            f"(Bach {BACH['ends_first']}); on the leading note {pct(sum(s['ends_leading'] for s in subjects), n)} "
            f"(Bach {BACH['ends_leading']})",
            f"  ends off the tonic triad {pct(sum(s['final'] not in _TONIC_TRIAD for s in subjects), n)} (Bach's "
            f"endings at our openings {100 * off:.1f}%); finals {_shares(Counter(s['final'] for s in subjects))}"]


def line_report(subjects: Sequence[Record]) -> list[str]:
    """Part 2 of one frame length's census, as printed lines."""
    return [*_operations(subjects), *_seq(subjects), *_shape(subjects), *_close(subjects)]
