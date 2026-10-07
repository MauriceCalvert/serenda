"""Falsifiable checks for tracked_output: a path under the root output/ is REFUSED, src/output/
(the notation package) and docs/ are not, and the live index holds nothing under output/."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tracked_output  # noqa: E402


def check_a_design_tracked_under_output_is_refused() -> None:
    errors: list[str] = tracked_output.tracked_output_errors(["output/fortspinnung/design_fortspinnung.md"])
    assert len(errors) == 1
    assert errors[0].startswith("output/fortspinnung/design_fortspinnung.md:")


def check_every_tracked_scratch_path_is_named() -> None:
    tracked: list[str] = ["output/a.md", "docs/b.md", "output/c/d.json"]
    assert len(tracked_output.tracked_output_errors(tracked)) == 2


def check_the_notation_package_and_docs_are_not_scratch() -> None:
    tracked: list[str] = ["src/output/notation.py", "docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md",
                          "outputs.md"]
    assert tracked_output.tracked_output_errors(tracked) == []


def check_the_index_tracks_nothing_under_output() -> None:
    assert tracked_output.tracked_output_errors(tracked_output.tracked_paths()) == []
