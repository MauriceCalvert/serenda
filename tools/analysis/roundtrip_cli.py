"""CLI for the round-trip gate (A010: src/ is library code, entry points live here).

The JUDGEMENT moved to `analysis.proof.roundtrip` (plan stage 5) so a gate can call it and
a test can run it; what is left here is argv parsing and the PASS/FAIL ledger, which is the
only thing that should print (L016).

    tools\analysis\roundtrip_cli.py <out.note>

Run the executor first -- `tools/analysis/grammar_executor.py <grammar.yaml> <out.note>` --
or run both through `tests/analysis/roundtrip_gate_test.py`, which is the gate proper.
"""
from __future__ import annotations

import argparse
import logging

from analysis.proof.roundtrip import recover

logger = logging.getLogger(__name__)

_DEFAULT_NOTE = "src/analysis/proof/out.note"


def main() -> int:
    ap = argparse.ArgumentParser(description="Recover a grammar from executed notes.")
    ap.add_argument("note", nargs="?", default=_DEFAULT_NOTE,
                    help=f"the executor's .note (default {_DEFAULT_NOTE})")
    verdict = recover(ap.parse_args().note)
    logger.info("ROUND-TRIP: grammar -> executor -> notes -> recovered grammar")
    for item in verdict.recoveries:
        logger.info("  [%s] %-52s %s", "PASS" if item.holds else "FAIL",
                    item.element, item.evidence)
    logger.info("%s", "ROUND-TRIP HOLDS" if verdict.holds
                else f"ROUND-TRIP BROKEN: {list(verdict.broken)}")
    return 0 if verdict.holds else 1


if __name__ == "__main__":                       # CLI entry (L016: output only here)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    raise SystemExit(main())
