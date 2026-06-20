"""Render the full-corpus mined head gestures to a MIDI you can listen to.

Each gesture is instantiated in C major and laid out one per fresh bar (rest
bar between). Writes out/audition.midi plus out/audition.txt -- a manifest
mapping each gesture, in play order, to its rank, counts, and source BWV so you
can follow what you are hearing.

    PYTHONPATH=. <barok-venv>/python render_audition.py
"""
import os

from pipeline.constants import TOP_N
from pipeline.emit import _bwv
from pipeline.render import RenderedGesture, write_audition_midi

from run_mine_heads import collect_scored

_HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_DIR = os.path.join(_HERE, "out")
_NAME = "audition"


def main() -> None:
    scored = collect_scored()
    top = scored[:TOP_N]
    assert top, "nothing scored -- run the miner first"

    gestures = [
        RenderedGesture(
            label=f"#{i:02d}",
            intervals=s.figure.intervals,
            durations=s.figure.modal_durations,
        )
        for i, s in enumerate(top)
    ]
    os.makedirs(_OUT_DIR, exist_ok=True)
    start_bars = write_audition_midi(gestures, _OUT_DIR, _NAME)

    manifest = os.path.join(_OUT_DIR, f"{_NAME}.txt")
    with open(manifest, "w", encoding="utf-8") as handle:
        handle.write("bar | rank  | bach/base | intervals | rhythm | source\n")
        for bar, s in zip(start_bars, top):
            rhythm = "-".join(_frac(d) for d in s.figure.modal_durations)
            handle.write(
                f"{bar:3d} | {s.rank:5.2f} | {s.bach_count:2d}/{s.baseline_count:<2d} | "
                f"{s.figure.intervals} | {rhythm} | "
                f"{_bwv(s.figure.example.source_file)} bar {s.figure.example.first_bar}\n"
            )
    print(f"wrote {len(top)} gestures -> {os.path.join(_OUT_DIR, _NAME)}.midi")
    print(f"manifest -> {manifest}")


def _frac(value: float) -> str:
    from fractions import Fraction
    fraction = Fraction(value).limit_denominator(64)
    return f"{fraction.numerator}/{fraction.denominator}"


if __name__ == "__main__":
    main()
