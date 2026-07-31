"""CLI entry for ``subject_generator.subject_writer`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/subject_generator/subject_writer.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""
import logging

import argparse
import logging
from pathlib import Path
from subject_generator.subject_writer_cli import (
    build_seeds,
    run_generation,
    write_outputs,
    _generate_one,
)
from subject_generator.subject_writer_shared import (
    _add_voice,
    _to_ticks,
    AFFECTS_DIR,
    CS1_OCTAVE_OFFSET,
    CS2_OCTAVE_OFFSET,
    FRAGMENT_SHIFTS,
    GAP_BARS,
    GENRES_DIR,
    OUTPUT_DIR,
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    VOICE_VELOCITIES,
)

from subject_generator.subject_writer import logger


# A CLI owns its logger; borrowing the library's would file this script's output
# under the library's name.
logger: logging.Logger = logging.getLogger(__name__)

# A CLI owns its logger; borrowing the library's would file this script's output
# under the library's name.
logger: logging.Logger = logging.getLogger(__name__)

def main() -> None:
    """Generate top-N subjects from a single seed and write demo MIDI and .note files."""
    parser = argparse.ArgumentParser(description="Subject generator listening demo")
    parser.add_argument("--affect", default="Freude", help="Affect name (default: Freude)")
    parser.add_argument("--genre",  default="invention", help="Genre name (default: invention)")
    parser.add_argument("--n",      type=int, default=1, help="Number of best subjects (default: 1)")
    parser.add_argument("--tempo",  type=int, default=110, help="Tempo BPM (default: 110)")
    parser.add_argument("--seed",   type=int, default=None,  help="Seed (default: random)")
    parser.add_argument("--key",    type=str, default="C",  help="Home key override (e.g. C, Am)")
    parser.add_argument("--out",    type=Path, default=OUTPUT_DIR, help="Output directory")
    parser.add_argument("--workers", type=int, default=None, help="Parallel worker processes (default: CPU count)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
    args.out.mkdir(parents=True, exist_ok=True)

    seeds: list[int] = build_seeds(seed=args.seed, n=args.n)
    pairs_with_seeds = run_generation(
        seeds=seeds, genre=args.genre, affect=args.affect,
        key=args.key, workers_arg=args.workers,
    )
    write_outputs(
        pairs_with_seeds=pairs_with_seeds, affect=args.affect,
        out=args.out, tempo=args.tempo,
    )
    logger.info("Done. %d subjects written to %s", len(pairs_with_seeds), args.out)


if __name__ == "__main__":
    main()
