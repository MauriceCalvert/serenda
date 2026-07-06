"""Render a full fortspinnung prelude THROUGH compose() to a directory (item 1a.1).

Unlike tools/prelude_audition.py (which serialises the tower's events straight to
a mechanical .mid), this routes the prelude through the shared compose() pipeline,
so the operator hears it WITH dynamics, engraving and humanisation for the first
time (finding 0124). compose() writes ``fortspinnung_<key>_<seed>.mid`` (the
mechanical score render) and ``.human.mid`` (the performance render) plus the
.note into ``--out-dir`` (default D:\\Downloads). The operator judges by ear.

Usage:
    python tools/fortspinnung_audition.py --home C [--seed 42] [--out-dir D:\\Downloads]
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fortspinnung_compose import compose_fortspinnung  # noqa: E402
from repetition_cli import warn_repetition  # noqa: E402  (sibling tool)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("fortspinnung_audition")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a full fortspinnung prelude through compose().")
    parser.add_argument("--home", default="C", metavar="KEY",
                        help="home key (sharp notation, e.g. C, F#, Am)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out-dir", default="D:\\Downloads", metavar="DIR")
    parser.add_argument("--tempo", type=int, default=None, metavar="BPM",
                        help="playback tempo override (default: the genre tempo)")
    args = parser.parse_args()

    result = compose_fortspinnung(
        home_key=args.home, seed=args.seed, output_dir=Path(args.out_dir),
        tempo_bpm=args.tempo,
    )
    # Every render to Downloads is gated (operator ruling 2026-07-04): surface
    # a literal loop as a WARNING before the ear is spent on it.
    warn_repetition(path=Path(result.mid_path))
    errors = [f for f in result.faults if f.severity == "error"]
    _logger.info(
        "wrote %s (+ .human.mid, .note) -- %d notes, %d bars, %d hard faults",
        result.mid_path, len(result.notes), result.plan.total_bars, len(errors),
    )
    if errors:
        _logger.warning("hard faults: %s", [(f.kind, f.detail) for f in errors[:8]])


if __name__ == "__main__":
    main()
