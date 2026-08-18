"""CLI entry for ``corpus.tools.build_subjects`` (A010: src/ is library code, entry points
live here). Extract opening subjects (subject + bass, C/Am) from corpus/samples/ into
corpus/subjects/.

    PYTHONPATH=src .venv\\Scripts\\python.exe tools\\corpus\\build_subjects_cli.py
"""

import argparse
import logging

from corpus.tools.build_subjects import _COMPOSERS, _SAMPLES, _SUBJECTS, build_composer

logger: logging.Logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Extract opening subjects (subject + bass, C/Am) from corpus/samples/ "
                    "into corpus/subjects/.")
    parser.add_argument("--samples", default=_SAMPLES, help="input dir (default: corpus/samples)")
    parser.add_argument("--subjects", default=_SUBJECTS, help="output dir (default: corpus/subjects)")
    parser.add_argument("composers", nargs="*", default=list(_COMPOSERS),
                        help=f"composers (default: {', '.join(_COMPOSERS)})")
    args = parser.parse_args()
    composers = args.composers or list(_COMPOSERS)
    totals = [build_composer(args.samples, c, args.subjects) for c in composers]
    written = sum(w for w, _ in totals)
    skipped = sum(s for _, s in totals)
    logger.info("done: %d subject(s), %d skipped across %d composer(s)",
                written, skipped, len(composers))


if __name__ == "__main__":
    main()
