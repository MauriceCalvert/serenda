"""Tests for the deterministic dossier renderer (analysis_harness.md move D)."""
from __future__ import annotations

import json
import os

from analysis.contract.dossier import render

_JSON = os.path.normpath(os.path.join(
    os.path.dirname(__file__), "..", "..", "docs", "Tier3_Design",
    "telemann_fantaisie_analysis"))


def _result(name: str) -> dict:
    with open(os.path.join(_JSON, name), encoding="utf-8") as handle:
        return json.load(handle)


def check_render_opening_has_all_sections() -> None:
    md = render("opening", _result("workflow_result.json"), title="Telemann")
    for section in ("# Telemann", "## Archetypes", "## Three picks", "## Vocabulary",
                    "## Reuse", "## Verdicts"):
        assert section in md, f"missing {section!r}"


def check_render_form_has_all_sections() -> None:
    md = render("form", _result("form_result.json"))
    for section in ("## Form types", "Dominant pattern", "## Vocabulary", "## Verdicts"):
        assert section in md, f"missing {section!r}"
