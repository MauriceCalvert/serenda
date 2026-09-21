# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""Does a composed solo line HOLD a figure? The shape census behind finding #0513.

Read-then-report over a composed piece: it reads the ``.note`` beside its ``.trace``, groups the
woven surface into the piece's OWN figure windows (the trace's ``L1 Weave`` line names the slot
count, so the grain is the piece's and not a fixed number -- #0513 records that a fixed window
inverts the result), reduces each window to the generator's own SHAPE alphabet, and reports the
commonest shape's share of windows together with the runs of CONSECUTIVE windows it covers.

A ``Shape`` here is what ``composition_model.solo_line_shape`` holds: the profile TOKEN of each
interior interval, the sign times (0 repeat, 1 step of at most two semitones, 2 leap). The onsets
are uniform across a woven window, so the profile is the whole shape.

The numbers to read it against are Bach's, measured in #0513 and NOT re-derived here (they are on
record): his commonest window shape covers 0.195 (BWV 1007), 0.202 (1009) and 0.411 (1010) of the
windows, and runs in stretches of mean 5.33 / 5.78 / 6.29. #0513's own reading of this engine
before the fix is a share of 0.024 in runs of ONE.

Usage:
    .venv/Scripts/python tools/probe_figure_hold.py output/f0513/base_1006/cello_prelude_C_1006.note
"""
import argparse
import csv
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

# The trace line the weave writes (`composition_model.solo_line_trace.weave_line`): it names how
# many notes the surface holds, over how many figure windows, of how many slots each.
_WEAVE: re.Pattern[str] = re.compile(
    r"^L1 Weave: (\d+) notes over (\d+) figure windows of (\d+) slots")
_STEP_SEMITONES: int = 2          # a profile token of 1 is a step of at most two semitones
_TRACE_SUFFIX: str = ".trace"


@dataclass(frozen=True)
class Census:
    """One piece's shape census at its own figure window."""
    name:     str
    slots:    int
    windows:  int
    distinct: int
    share:    float
    runs:     tuple[int, ...]

    @property
    def mean_run(self) -> float:
        return sum(self.runs) / len(self.runs)


def token(*, before: int, after: int) -> int:
    """One profile token: the sign times 0 repeat, 1 step of at most two semitones, 2 leap."""
    gap = after - before
    if gap == 0:
        return 0
    size = 1 if abs(gap) <= _STEP_SEMITONES else 2
    return size if gap > 0 else -size


def shape(*, midis: list[int]) -> tuple[int, ...]:
    """One window's shape: its interior intervals as profile tokens."""
    return tuple(token(before=a, after=b) for a, b in zip(midis, midis[1:]))


def read_weave(*, trace: Path) -> tuple[int, int]:
    """`(notes, slots)` for the woven surface, from the trace's own weave line."""
    assert trace.is_file(), f"{trace}: no trace beside the .note; compose writes both"
    hits = [_WEAVE.match(line) for line in trace.read_text(encoding="utf-8").splitlines()]
    found = [one for one in hits if one]
    assert len(found) == 1, (
        f"{trace}: {len(found)} 'L1 Weave:' lines -- is this a solo_line piece?")
    return int(found[0].group(1)), int(found[0].group(3))


def read_midis(*, note: Path) -> list[int]:
    """Every note of the piece in onset order, as MIDI."""
    with note.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows, f"{note}: no notes"
    return [int(row["midi"]) for row in rows]


def runs_of(*, shapes: list[tuple[int, ...]], wanted: tuple[int, ...]) -> tuple[int, ...]:
    """The lengths of the runs of CONSECUTIVE windows carrying `wanted`."""
    found: list[int] = []
    run = 0
    for one in shapes:
        run = run + 1 if one == wanted else 0
        if run == 1:
            found.append(1)
        elif run > 1:
            found[-1] = run
    return tuple(found)


def census(*, note: Path) -> Census:
    """One piece's whole census."""
    notes, slots = read_weave(trace=note.with_suffix(_TRACE_SUFFIX))
    midis = read_midis(note=note)
    assert len(midis) >= notes, f"{note}: {len(midis)} notes but the trace wove {notes}"
    assert notes % slots == 0, f"{note}: {notes} woven notes do not divide into windows of {slots}"
    shapes = [shape(midis=midis[i:i + slots]) for i in range(0, notes, slots)]
    counted = Counter(shapes)
    top, seen = counted.most_common(1)[0]
    return Census(name=note.stem, slots=slots, windows=len(shapes), distinct=len(counted),
                  share=seen / len(shapes), runs=runs_of(shapes=shapes, wanted=top))


def report(*, found: list[Census]) -> None:
    """The census table, one row per piece."""
    print(f"{'piece':34} {'slots':>5} {'windows':>7} {'distinct':>8} {'share':>6} "
          f"{'runs':>5} {'mean':>5} {'longest':>7}")
    for one in found:
        print(f"{one.name:34} {one.slots:5} {one.windows:7} {one.distinct:8} {one.share:6.3f} "
              f"{len(one.runs):5} {one.mean_run:5.2f} {max(one.runs):7}")
    print("\nBach, measured in #0513 and not re-derived: share 0.195 (BWV 1007), 0.202 (1009), "
          "0.411 (1010); mean run 5.33 / 5.78 / 6.29.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("notes", nargs="+", type=Path, help="composed .note files")
    args = parser.parse_args()
    report(found=[census(note=one) for one in args.notes])


if __name__ == "__main__":
    main()
