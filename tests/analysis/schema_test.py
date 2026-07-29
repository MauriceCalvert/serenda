"""Falsifiable tests for the output contract (analysis_harness.md move D).

Reduced 2026-07-28: the round-trip and reject-fixture checks loaded the committed Telemann
dossier JSONs, which were deleted with the corpus that produced them. Only the check that
needs no fixture survives. When the canonical corpus lands, the round-trip checks should
come back on SYNTHETIC fixtures rather than on committed analysis output -- a test whose
fixture is a build artefact dies with that artefact.
"""
from __future__ import annotations

import pytest

from analysis.contract.contract_schema import load


def check_unknown_kind_throws() -> None:
    with pytest.raises(AssertionError):
        load("bogus", {})
