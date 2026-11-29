"""How far does the LINE move from one bar of a Bach sequence to the next? (W6 section 3)

    .venv/Scripts/python.exe tools/research/probe_sequence_line_step.py [slice ...]

ONE statistic. `sequence_spans.yaml` records a run's ROOT step per bar (a folded diatonic step,
read off the decorated harmony labels). W6 section 3 needs the MELODIC step the line takes between
consecutive bars of the same run, because that is what the episode transposes. For every floor-3
run and every voice, each pair of adjacent bars with the same note count (>= 3 notes) is aligned
note for note; the line's step is the MODE of the per-note diatonic differences, and the pair is
EXACT when every note moves by it (a literal transposition of the bar). A pair whose note counts
differ is a varied repetition and is counted apart, never forced into a step.

Mechanical only: it reports what the line does, never whether it should.
"""
# lawcheck: M008 a measurement script, one function per statistic, like its probe_* siblings.
from __future__ import annotations

import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import NOTE_LETTERS

_ROOT: Path = Path(__file__).resolve().parents[2]
_BAR = re.compile(r"^-- bar\s+(\d+)\s")
_VOICE = re.compile(r"^\s+([SATB]):\s+(.*)$")
_WORK = re.compile(r"BWV\s*(\d+)")
_PITCH = re.compile(r"^([A-G])[#b]*(-?\d+)$")
_LETTERS: tuple[str, ...] = NOTE_LETTERS
# A bar of fewer notes has no line to align.
_MIN_NOTES: int = 3


def diatonic(token: str) -> int:
    """The diatonic position (letter + 7 x octave) of a decorated pitch token (`A#4` -> A4)."""
    match = _PITCH.match(token.split(":")[0])
    assert match, f"not a pitch token: {token!r}"
    return _LETTERS.index(match.group(1)) + 7 * int(match.group(2))


def bars_of(path: Path) -> dict[int, dict[str, list[int]]]:
    """bar -> voice letter -> the bar's diatonic positions, off one `decorated/<id>.txt`."""
    out: dict[int, dict[str, list[int]]] = {}
    bar: int = -1
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        header, voiced = _BAR.match(line), _VOICE.match(line)
        if header:
            bar = int(header.group(1))
            out[bar] = {}
        elif voiced and bar > 0:
            out[bar][voiced.group(1)] = [diatonic(t) for t in voiced.group(2).split()]
    return out


def pair_step(a: list[int], b: list[int]) -> tuple[int, bool] | None:
    """(the line's step from bar a to bar b, whether every note moves by it), or None when the
    two bars cannot be aligned note for note."""
    if len(a) != len(b) or len(a) < _MIN_NOTES:
        return None
    diffs: list[int] = [y - x for x, y in zip(a, b)]
    step, count = Counter(diffs).most_common(1)[0]
    return step, count == len(diffs)


def measure(slice_name: str) -> dict[int, Counter]:
    """root step -> Counter of (line step, exact) over every alignable adjacent bar pair."""
    root: Path = _ROOT / "data" / "mined" / slice_name
    spans: dict = yaml.safe_load((root / "sequence_spans.yaml").read_text(encoding="utf-8"))
    named: dict[str, dict[int, dict[str, list[int]]]] = {}
    for piece in sorted((root / "piece").glob("*.txt")):
        work = _WORK.search(piece.read_text(encoding="utf-8").splitlines()[0])
        if work:
            named[work.group(1)] = bars_of(root / "decorated" / piece.name)
    out: dict[int, Counter] = {}
    unaligned: Counter = Counter()
    for work, data in spans["per_work"].items():
        bars = named.get(_WORK.search(work).group(1), {})  # type: ignore[union-attr]
        for first, length, root_step in data.get("runs_3") or []:
            for voice in ("S", "A", "T", "B"):
                units = [bars.get(first + i, {}).get(voice, []) for i in range(length)]
                for a, b in zip(units, units[1:]):
                    got = pair_step(a, b)
                    if got is None:
                        unaligned[root_step] += 1 if a and b else 0
                        continue
                    out.setdefault(root_step, Counter())[got] += 1
    for root_step, count in sorted(unaligned.items()):
        out.setdefault(root_step, Counter())[("unaligned", False)] += count
    return out


def _value(token: str) -> Fraction:
    """A decorated token's note value in whole notes (`16` a semiquaver, `8.` a dotted quaver,
    `~0.0417` an irregular value the decorator could only approximate)."""
    raw: str = token.split(":")[2]
    if raw.startswith("~"):
        return Fraction(raw[1:]).limit_denominator(96)
    base: Fraction = Fraction(1, int(raw.rstrip(".")))
    return base * Fraction(3, 2) if raw.endswith(".") else base


def halves_of(path: Path) -> dict[int, dict[str, tuple[list[int], list[int]]]]:
    """bar -> voice -> (first-half, second-half) diatonic positions, splitting each bar's notes by
    their accumulated onset at half a 4/4 bar."""
    out: dict[int, dict[str, tuple[list[int], list[int]]]] = {}
    bar: int = -1
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        header, voiced = _BAR.match(line), _VOICE.match(line)
        if header:
            bar = int(header.group(1))
            out[bar] = {}
        elif voiced and bar > 0:
            first: list[int] = []
            second: list[int] = []
            onset: Fraction = Fraction(0)
            for token in voiced.group(2).split():
                (first if onset < Fraction(1, 2) else second).append(diatonic(token))
                onset += _value(token)
            out[bar][voiced.group(1)] = (first, second)
    return out


def measure_halves(slice_name: str) -> Counter:
    """Within each bar of a floor-3 run (4/4 works only): (step from the first half to the second,
    exact) for every voice whose halves align note for note, else ('unaligned', False)."""
    root: Path = _ROOT / "data" / "mined" / slice_name
    spans: dict = yaml.safe_load((root / "sequence_spans.yaml").read_text(encoding="utf-8"))
    out: Counter = Counter()
    for piece in sorted((root / "piece").glob("*.txt")):
        text: list[str] = piece.read_text(encoding="utf-8").splitlines()
        work = _WORK.search(text[0])
        if not work or not any(line.startswith("metre 4/4") for line in text[:3]):
            continue
        halves = halves_of(root / "decorated" / piece.name)
        data: dict = next((d for w, d in spans["per_work"].items()
                           if _WORK.search(w) and _WORK.search(w).group(1) == work.group(1)), {})
        for first, length, _step in data.get("runs_3") or []:
            for bar in range(first, first + length):
                for voice, (a, b) in halves.get(bar, {}).items():
                    got = pair_step(a, b)
                    out[got if got is not None else ("unaligned", False)] += 1
    return out


def report(slice_name: str) -> None:
    print(f"== {slice_name}: root step -> line step (EXACT = every note moves by it)")
    for root_step, counts in sorted(measure(slice_name).items()):
        cells = ", ".join(
            f"{step}{'*' if exact else ''}: {n}" for (step, exact), n in counts.most_common())
        print(f"  root {root_step:+d}: {cells}")
    halves: Counter = measure_halves(slice_name)
    cells = ", ".join(f"{step}{'*' if exact else ''}: {n}" for (step, exact), n in halves.most_common())
    print(f"  inside a run bar, first half -> second half (4/4 only): {cells}")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["inventions"]:
        report(name)
