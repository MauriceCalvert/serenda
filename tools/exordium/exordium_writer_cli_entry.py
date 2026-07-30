"""CLI entry for ``exordium.exordium_writer`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/exordium/exordium_writer.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging
import random
from pathlib import Path

from exordium.exordium_writer import OUTPUT_DIR


# A CLI owns its logger; borrowing the library's would file this script's output
# under the library's name.
logger: logging.Logger = logging.getLogger(__name__)

def main() -> None:
    """Generate once, write exordium demos for both genres, cell parade, and subject YAML."""
    # Lazy import: the CLI runner pulls in the brief resolver (and the CP-SAT
    # subject engine), which imports the composition_model registry -- a cycle if
    # taken at module load. main() is CLI-only, so importing here keeps the
    # library import path acyclic.
    from exordium.exordium_writer_cli import run_exordium
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Exordium listening demo writer",
    )
    parser.add_argument("--seed", type=int, default=None, help="Seed (default: random)")
    parser.add_argument("--key", type=str, default="C", help="Home key (default: C)")
    parser.add_argument("--tempo", type=int, default=100, help="Tempo BPM (default: 100)")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR, help="Output directory")
    args: argparse.Namespace = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
    seed: int = args.seed if args.seed is not None else random.randint(0, 2**31 - 1)
    logger.info("Seed: %s", seed)
    run_exordium(out=args.out, key=args.key, seed=seed, tempo=args.tempo)


if __name__ == "__main__":
    main()
