"""Run exordium_writer.py across all supported keys.

Usage:
    python tools/exordium_all_keys.py [--seed 42] [--tempo 100] [--out output/exordium_all]
"""
import argparse
import logging
import subprocess
import sys
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent

# ALL_KEYS: tuple[str, ...] = (
#     # Major
#     "C", "D", "E", "F", "G", "A", "B",
#     "C#", "F#", "Bb", "Eb", "Ab",
#     # Minor
#     "Cm", "Dm", "Em", "Fm", "Gm", "Am", "Bm",
#     "C#m", "F#m", "Bbm", "Ebm", "Abm",
# )
# ALL_KEYS: tuple[str, ...] = (
# "A","Am","Bb","Bbm","C","Cm","C#","C#m","D","Dm","Eb","Ebm","F","Fm"
# )
ALL_KEYS: tuple[str, ...] = (
"C","C","C","C"
)

logger: logging.Logger = logging.getLogger(__name__)

def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Run exordium_writer across all supported keys",
    )
    parser.add_argument("--seed", type=int, default=None, help="Seed (default: None)")
    parser.add_argument("--tempo", type=int, default=100, help="Tempo BPM (default: 100)")
    parser.add_argument(
        "--out", type=Path,
        default=_ROOT / "output" / "exordium_all",
        help="Output directory",
    )
    args: argparse.Namespace = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    passed: list[str] = []
    failed: list[tuple[str, str]] = []

    for key in ALL_KEYS:
        logger.info("--- Key: %s ---", key)
        cmd: list[str] = [
            sys.executable, str(_ROOT / "tools" / "exordium_writer.py"),
            "--key", key,
            "--tempo", str(args.tempo),
            "--out", str(args.out),
        ]
        if args.seed is not None:
            cmd.extend(["--seed", str(args.seed)])
        result: subprocess.CompletedProcess = subprocess.run(
            cmd, capture_output=True, text=True, timeout=600,
        )
        if result.returncode == 0:
            passed.append(key)
            logger.info("  OK")
        else:
            last_lines: str = "\n".join(result.stderr.strip().splitlines()[-5:])
            failed.append((key, last_lines))
            logger.error("  FAILED:\n%s", last_lines)

    logger.info("=== Summary ===")
    logger.info("Passed: %d/%d  %s", len(passed), len(ALL_KEYS), passed)
    if failed:
        logger.error("Failed: %d/%d", len(failed), len(ALL_KEYS))
        for key, err in failed:
            logger.error("  %s: %s", key, err.splitlines()[-1] if err else "unknown")


if __name__ == "__main__":
    main()
