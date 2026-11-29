"""#0435's own census: how far does the continuing UPPER voice move into a lower-led entry?

    .venv\\Scripts\\python.exe tools\\research\\probe_lower_led_seam.py <dir> [<dir> ...]

Reads composed OUTPUT only (`.note` + `.trace`); it imports nothing from `src/`, so it
measures any commit's pieces without sharing that commit's code.

The population is #0435's, unchanged since the finding was filed: every development entry
the LOWER voice leads (`L2 Entry bar N ... voice=1`, N >= 3), and the move the continuing
UPPER voice (track 0) makes from its last note before the bar to its first note inside it.
`under` is whether that first note opens BELOW the lead's own first note at a shared onset --
the finding's refuted half, kept because a census that stops reporting it cannot show it
stays refuted.

What this adds to the version the #0408 session left in a scratch directory, and the whole
reason it exists: **the breakdown by the KIND OF SPAN THAT PRECEDES THE ENTRY**. The plan
block after `L1 Plan:` lists every span in start-bar order, so the span preceding an entry is
the line before it. The classes do not share a mechanism -- an episode-preceded seam is aimed
by `episode.render_free_tail_prep`, a cadence-preceded one by the cadence stamp, and an
entry-preceded one by nothing at all -- so one pooled figure hides which of them moved.

Bach, for the same population over BWV 772-786 (2026-09-21, `corpus/canonical.db`): n=296,
median 2, p90 7, an octave or more 3/296 = 1.0%, opens below the lead 0/296.

Mechanical only: it reports where the seams are, never whether they belong there.
"""

import csv
import re
import statistics
import sys
from fractions import Fraction
from pathlib import Path

_ENTRY = re.compile(r"^L2 Entry\s+bar (\d+) (\S+) (\S+) voice=(\d+)")
_EPISODE = re.compile(r"^L2 Episode bars (\d+)-(\d+) ")
_CADENCE = re.compile(r"^L2 Cadence bar (\d+) ")
_PLUNGE: int = 12          # an octave: Bach's short partner to the stepwise spine, 3/296
_FIRST_DEVELOPMENT_BAR: int = 3    # bars 1-2 are the exposition's own entries
_UPPER: int = 0
_LOWER: int = 1


def plan_spans(text: str) -> list[tuple[str, int, str, int]]:
    """(kind, start_bar, treatment, lead_voice) per span of the L1 plan block, in its order.

    The block is contiguous and already sorted by start bar (`tracer_plan_lines.plan_lines`),
    so reading it in order is reading the piece in order. It ends at the first line that is
    not a span, which is what keeps a demoted-cadence line elsewhere in the trace out.
    Treatment and lead voice are meaningful for an entry only; a non-entry carries `-` and -1.
    """
    spans: list[tuple[str, int, str, int]] = []
    started: bool = False
    for line in text.splitlines():
        if line.startswith("L1 Plan:"):
            started = True
            continue
        if not started:
            continue
        entry = _ENTRY.match(line)
        if entry is not None:
            spans.append(("entry", int(entry.group(1)), entry.group(3), int(entry.group(4))))
            continue
        episode, cadence = _EPISODE.match(line), _CADENCE.match(line)
        if episode is None and cadence is None:
            break
        kind: str = "episode" if episode is not None else "cadence"
        bar: str = episode.group(1) if episode is not None else cadence.group(1)
        spans.append((kind, int(bar), "-", -1))
    return spans


def sounded(note_path: Path) -> list[tuple[Fraction, int, int, int]]:
    """(offset, midi, track, bar) for every composed note."""
    with note_path.open(encoding="utf-8") as handle:
        return [(Fraction(r["offset"]), int(r["midi"]), int(r["track"]), int(r["bar"]))
                for r in csv.DictReader(handle)]


def seam_at(*, notes: list[tuple[Fraction, int, int, int]],
            bar: int) -> tuple[int, int, int, bool | None] | None:
    """(from, to, move, under) for the upper voice entering `bar`; None where a side is empty."""
    before = [n for n in notes if n[2] == _UPPER and n[3] < bar]
    upper = sorted((n for n in notes if n[2] == _UPPER and n[3] == bar), key=lambda n: (n[0], -n[1]))
    lower = sorted((n for n in notes if n[2] == _LOWER and n[3] == bar), key=lambda n: (n[0], n[1]))
    if not before or not upper or not lower:
        return None
    last = max(before, key=lambda n: (n[0], n[1]))
    under: bool | None = upper[0][1] < lower[0][1] if upper[0][0] == lower[0][0] else None
    return last[1], upper[0][1], upper[0][1] - last[1], under


def seams(folder: Path) -> list[tuple[str, int, str, str, int, int, int, bool | None]]:
    """(piece, bar, treatment, preceding-kind, from, to, move, under) per lower-led entry."""
    rows: list[tuple[str, int, str, str, int, int, int, bool | None]] = []
    for trace in sorted(folder.glob("*.trace")):
        note: Path = trace.with_suffix(".note")
        if not note.is_file():
            continue
        notes = sounded(note)
        spans = plan_spans(trace.read_text(encoding="utf-8", errors="replace"))
        for index, (kind, bar, treatment, lead) in enumerate(spans):
            if kind != "entry" or lead != _LOWER or bar < _FIRST_DEVELOPMENT_BAR or index == 0:
                continue
            seam = seam_at(notes=notes, bar=bar)
            if seam is None:
                continue
            rows.append((trace.stem, bar, treatment, spans[index - 1][0]) + seam)
    return rows


def p90(values: list[int]) -> int:
    """Nearest-rank 90th percentile -- the value at rank ceil(0.9n), no interpolation."""
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, -(-9 * len(ordered) // 10) - 1)]


def report(folders: list[Path]) -> None:
    """The per-preceding-span census, then every seam of an octave or more."""
    rows = [r for folder in folders for r in seams(folder)]
    assert rows, f"no composed piece with a .trace and a .note under {[str(f) for f in folders]}"
    print(f"{'preceding span':<16} {'n':>4} {'median':>7} {'p90':>5} {'max':>5} "
          f"{'>=12st':>7} {'falls>=12':>10} {'under':>6}")
    for kind in ("episode", "cadence", "entry", "ALL"):
        chosen = rows if kind == "ALL" else [r for r in rows if r[3] == kind]
        if not chosen:
            continue
        moves = [abs(r[6]) for r in chosen]
        print(f"{kind:<16} {len(chosen):>4} {statistics.median(moves):>7.1f} {p90(moves):>5} "
              f"{max(moves):>5} {sum(1 for m in moves if m >= _PLUNGE):>7} "
              f"{sum(1 for r in chosen if r[6] <= -_PLUNGE):>10} "
              f"{sum(1 for r in chosen if r[7]):>6}")
    print("\nevery seam of an octave or more:")
    for piece, bar, treat, kind, lo, hi, move, _u in sorted(rows, key=lambda r: -abs(r[6])):
        if abs(move) >= _PLUNGE:
            print(f"  {piece:<20} bar {bar:>2}  after {kind:<8} {treat:<15} "
                  f"{lo:>3} -> {hi:>3} ({move:+d})")
    # The ENTRY-preceded class in full. It is the smallest class and the only one no
    # mechanism reaches (no episode to direct, no cadence stamp), so #0435's disposition
    # turns on it row by row rather than on its summary line.
    print("\nthe ENTRY-preceded class, every row:")
    for piece, bar, treat, kind, lo, hi, move, _u in sorted(rows, key=lambda r: (r[0], r[1])):
        if kind == "entry":
            print(f"  {piece:<20} bar {bar:>2}  {treat:<15} {lo:>3} -> {hi:>3} ({move:+d})")


report([Path(a) for a in sys.argv[1:]])
